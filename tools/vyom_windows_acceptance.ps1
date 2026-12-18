param(
    [string]$ExePath = ".\dist\Vyom.exe",
    [string]$OutputPath = ".\M10_4_windows_preflight.json",
    [switch]$AttemptLaunchSmokeTest,
    [switch]$CollectManualEvidence,
    [switch]$RequirePackageManifest
)

# Windows PowerShell 3-compatible, read-only host preflight + optional "exit" smoke test.
# This deliberately does not exercise user files, microphone recording, or UI automation.
$ErrorActionPreference = "Stop"
$checks = New-Object 'System.Collections.Generic.List[object]'
$scriptExitCode = 0
$os = $null
$osVersionText = "unknown"
$osCaption = "unknown"
$osBuild = "unknown"
$osSupported = $false
$memoryMb = $null

function Test-JsonHasDuplicateObjectKeys {
    param([string]$JsonText)

    # PowerShell 3's ConvertFrom-Json accepts duplicate object properties and
    # keeps one value. Scan JSON string tokens first so package identity cannot
    # depend on which duplicate a parser happens to retain.
    $objectKeyScopes = New-Object System.Collections.ArrayList
    $index = 0
    while ($index -lt $JsonText.Length) {
        $character = $JsonText[$index]
        if ($character -eq '"') {
            $tokenStart = $index
            $index++
            $escaped = $false
            while ($index -lt $JsonText.Length) {
                $current = $JsonText[$index]
                if ($escaped) {
                    $escaped = $false
                } elseif ($current -eq '\') {
                    $escaped = $true
                } elseif ($current -eq '"') {
                    break
                }
                $index++
            }
            if ($index -ge $JsonText.Length) { return $false }

            $token = $JsonText.Substring($tokenStart, $index - $tokenStart + 1)
            $next = $index + 1
            while ($next -lt $JsonText.Length -and [char]::IsWhiteSpace($JsonText[$next])) {
                $next++
            }
            if ($next -lt $JsonText.Length -and $JsonText[$next] -eq ':' -and $objectKeyScopes.Count -gt 0) {
                try {
                    $key = [string](ConvertFrom-Json -InputObject $token -ErrorAction Stop)
                } catch {
                    return $false
                }
                $scope = $objectKeyScopes[$objectKeyScopes.Count - 1]
                if (-not $scope.Add($key)) { return $true }
            }
            $index++
            continue
        }
        if ($character -eq '{') {
            $scope = New-Object 'System.Collections.Generic.HashSet[string]'
            [void]$objectKeyScopes.Add($scope)
        } elseif ($character -eq '}' -and $objectKeyScopes.Count -gt 0) {
            $objectKeyScopes.RemoveAt($objectKeyScopes.Count - 1)
        }
        $index++
    }
    return $false
}

if ([Environment]::Is64BitOperatingSystem) { $architecture = "x64" } else { $architecture = "x86" }

try {
    $os = Get-WmiObject -Class Win32_OperatingSystem -ErrorAction Stop
    $osVersion = [version]$os.Version
    $osVersionText = [string]$os.Version
    $osCaption = [string]$os.Caption
    $osBuild = [string]$os.BuildNumber
    $memoryMb = [long][math]::Round(([double]$os.TotalVisibleMemorySize / 1024), 0)
    # CPython 3.11's documented Windows baseline is Windows 8.1 (6.3) or newer.
    $osSupported = $osVersion -ge [version]"6.3"
    if ($osSupported) {
        $checks.Add([ordered]@{
            check_id = "os_compatibility"
            status = "pass"
            detail = "OS version meets the current Python 3.11 baseline (Windows 8.1 / version 6.3 or newer)."
            actual = $osVersionText
        })
    } else {
        $checks.Add([ordered]@{
            check_id = "os_compatibility"
            status = "block"
            detail = "This OS is below the current Python 3.11 baseline; no EXE launch was attempted."
            actual = $osVersionText
        })
        $scriptExitCode = 2
    }
} catch {
    $checks.Add([ordered]@{
        check_id = "os_facts"
        status = "fail"
        detail = "Unable to read Windows version/memory facts through WMI."
        actual = $_.Exception.GetType().Name
    })
    $scriptExitCode = 1
}

$exeFullPath = $null
$exeExists = $false
$exeSize = $null
$exeHash = $null
try {
    if ([System.IO.Path]::IsPathRooted($ExePath)) {
        $exeFullPath = [System.IO.Path]::GetFullPath($ExePath)
    } else {
        $exeFullPath = [System.IO.Path]::GetFullPath((Join-Path (Get-Location).Path $ExePath))
    }
    if (Test-Path -LiteralPath $exeFullPath -PathType Leaf) {
        $exe = Get-Item -LiteralPath $exeFullPath
        $exeExists = $true
        $exeSize = [long]$exe.Length
        $algorithm = [System.Security.Cryptography.SHA256]::Create()
        $stream = [System.IO.File]::OpenRead($exeFullPath)
        try {
            $exeHash = [BitConverter]::ToString($algorithm.ComputeHash($stream)).Replace("-", "").ToLowerInvariant()
        } finally {
            $stream.Dispose()
            $algorithm.Dispose()
        }
        if ($exeSize -ge 100000) {
            $checks.Add([ordered]@{
                check_id = "exe_present_and_nontrivial"
                status = "pass"
                detail = "Executable exists and is at least 100 KB."
                actual = $exeSize
            })
        } else {
            $checks.Add([ordered]@{
                check_id = "exe_present_and_nontrivial"
                status = "fail"
                detail = "Executable exists but is unexpectedly small."
                actual = $exeSize
            })
            $scriptExitCode = 1
        }
    } else {
        $checks.Add([ordered]@{
            check_id = "exe_present_and_nontrivial"
            status = "fail"
            detail = "Executable path does not exist."
            actual = [System.IO.Path]::GetFileName($ExePath)
        })
        if ($scriptExitCode -eq 0) { $scriptExitCode = 1 }
    }
} catch {
    $checks.Add([ordered]@{
        check_id = "exe_inspection"
        status = "fail"
        detail = "Executable metadata could not be read."
        actual = $_.Exception.GetType().Name
    })
    if ($scriptExitCode -eq 0) { $scriptExitCode = 1 }
}


$packageManifestRequired = ($RequirePackageManifest -or $CollectManualEvidence)
$packageManifestStatus = "not_required"
$packageManifestSourceCommit = $null
$packageManifestRunId = $null
$packageManifestExpectedHash = $null
$packageManifestPath = Join-Path (Split-Path -Parent $MyInvocation.MyCommand.Path) "package_manifest.json"
if (Test-Path -LiteralPath $packageManifestPath -PathType Leaf) {
    try {
        $manifestJson = Get-Content -LiteralPath $packageManifestPath -Raw
        if (Test-JsonHasDuplicateObjectKeys -JsonText $manifestJson) {
            throw "duplicate_package_manifest_key"
        }
        $manifest = ConvertFrom-Json -InputObject $manifestJson
        $packageManifestSourceCommit = [string]$manifest.source_commit
        $packageManifestRunId = [string]$manifest.workflow_run_id
        $packageManifestExpectedHash = [string]$manifest.exe_sha256
        $manifestSchemaValid = ([int]$manifest.schema_version -eq 1) -and ([string]$manifest.phase_id -eq "M10.4")
        $manifestCommitValid = $packageManifestSourceCommit -match '^[0-9a-fA-F]{40}$'
        $manifestRunValid = $packageManifestRunId -match '^[0-9]{1,20}$'
        $manifestHashValid = $packageManifestExpectedHash -match '^[0-9a-fA-F]{64}$'
        $manifestFileValid = ([string]$manifest.exe_file -eq [System.IO.Path]::GetFileName($exeFullPath))
        $manifestHashMatches = ($null -ne $exeHash) -and ($packageManifestExpectedHash -eq $exeHash)
        if ($manifestSchemaValid -and $manifestCommitValid -and $manifestRunValid -and $manifestHashValid -and $manifestFileValid -and $manifestHashMatches) {
            $packageManifestStatus = "verified"
            $checks.Add([ordered]@{
                check_id = "package_manifest_match"
                status = "pass"
                detail = "The package manifest identifies the source commit and matches the exact executable SHA-256."
                actual = $packageManifestSourceCommit
            })
        } else {
            $packageManifestStatus = "mismatch"
            $checks.Add([ordered]@{
                check_id = "package_manifest_match"
                status = "fail"
                detail = "The package manifest is invalid or does not match the executable filename/hash."
                actual = "manifest_mismatch"
            })
            if ($scriptExitCode -eq 0) { $scriptExitCode = 1 }
        }
    } catch {
        $packageManifestStatus = "invalid"
        $checks.Add([ordered]@{
            check_id = "package_manifest_match"
            status = "fail"
            detail = "The package manifest could not be parsed or validated."
            actual = $_.Exception.GetType().Name
        })
        if ($scriptExitCode -eq 0) { $scriptExitCode = 1 }
    }
} elseif ($packageManifestRequired) {
    $packageManifestStatus = "missing"
    $checks.Add([ordered]@{
        check_id = "package_manifest_match"
        status = "block"
        detail = "A package manifest is required before launch or manual acceptance."
        actual = "manifest_missing"
    })
    if ($scriptExitCode -eq 0) { $scriptExitCode = 3 }
}

$launch = [ordered]@{
    status = "not_attempted"
    exit_code = $null
    goodbye_detected = $false
    error_type = $null
}
if ($AttemptLaunchSmokeTest) {
    if (-not $osSupported) {
        $launch.status = "skipped_unsupported_os"
    } elseif (-not $exeExists) {
        $launch.status = "skipped_missing_exe"
    } elseif ($exeSize -lt 100000) {
        $launch.status = "skipped_invalid_exe"
    } elseif ($packageManifestStatus -ne "not_required" -and $packageManifestStatus -ne "verified") {
        $launch.status = "skipped_package_manifest_unverified"
    } else {
        $process = $null
        try {
            $startInfo = New-Object System.Diagnostics.ProcessStartInfo
            $startInfo.FileName = $exeFullPath
            $startInfo.WorkingDirectory = [System.IO.Path]::GetDirectoryName($exeFullPath)
            $startInfo.UseShellExecute = $false
            $startInfo.CreateNoWindow = $true
            $startInfo.RedirectStandardInput = $true
            $startInfo.RedirectStandardOutput = $true
            $startInfo.RedirectStandardError = $true

            $process = New-Object System.Diagnostics.Process
            $process.StartInfo = $startInfo
            [void]$process.Start()
            $stdoutTask = $process.StandardOutput.ReadToEndAsync()
            $stderrTask = $process.StandardError.ReadToEndAsync()
            $process.StandardInput.WriteLine("exit")
            $process.StandardInput.Close()

            $exited = $process.WaitForExit(30000)
            if (-not $exited) {
                $process.Kill()
                [void]$process.WaitForExit()
                $launch.status = "timeout"
                if ($scriptExitCode -eq 0) { $scriptExitCode = 1 }
            } else {
                $stdoutText = [string]$stdoutTask.Result
                $null = $stderrTask.Result
                $launch.exit_code = [int]$process.ExitCode
                $launch.goodbye_detected = ($stdoutText -match "Vyom\s*:\s*Goodbye")
                if ($process.ExitCode -eq 0 -and $launch.goodbye_detected) {
                    $launch.status = "pass"
                } else {
                    $launch.status = "fail"
                    if ($scriptExitCode -eq 0) { $scriptExitCode = 1 }
                }
            }
        } catch {
            $launch.status = "launch_error"
            $launch.error_type = $_.Exception.GetType().Name
            if ($scriptExitCode -eq 0) { $scriptExitCode = 1 }
        } finally {
            if ($null -ne $process) { $process.Dispose() }
        }
    }

    if ($launch.status -eq "pass") { $launchCheckStatus = "pass" }
    elseif ($launch.status -like "skipped_*") { $launchCheckStatus = "block" }
    else { $launchCheckStatus = "fail" }
    $checks.Add([ordered]@{
        check_id = "exe_launch_and_clean_exit"
        status = $launchCheckStatus
        detail = "Sends only the harmless 'exit' command and checks the process exits cleanly."
        actual = $launch.status
    })
}

$environmentKind = if ($env:GITHUB_ACTIONS -eq "true") { "github_actions_runner" } else { "local_windows_machine" }
if (-not $os) {
    $overall = "host_facts_unavailable"
} elseif (-not $osSupported) {
    $overall = "blocked_unsupported_os"
} elseif (-not $exeExists -or $exeSize -lt 100000) {
    $overall = "blocked_missing_or_invalid_exe"
} elseif ($packageManifestRequired -and $packageManifestStatus -ne "verified") {
    $overall = "blocked_package_manifest"
} elseif ($packageManifestStatus -eq "mismatch" -or $packageManifestStatus -eq "invalid") {
    $overall = "blocked_package_manifest"
} elseif ($AttemptLaunchSmokeTest -and $launch.status -ne "pass") {
    $overall = "launch_smoke_failed"
} elseif ($AttemptLaunchSmokeTest) {
    $overall = "preflight_passed_manual_acceptance_pending"
} else {
    $overall = "preflight_only_manual_acceptance_pending"
}
if ($exeFullPath) { $exeFileName = [System.IO.Path]::GetFileName($exeFullPath) } else { $exeFileName = [System.IO.Path]::GetFileName($ExePath) }

$manualAcceptance = @(
    [ordered]@{ id = "screen_observation"; status = "not_run"; note = "Read-only screen/UI observation; verify the active window and visible controls." },
    [ordered]@{ id = "typed_startup_and_exit"; status = "not_run"; note = "Safe text-mode launch and graceful exit." },
    [ordered]@{ id = "hindi_and_hinglish_text"; status = "not_run"; note = "Hindi, Roman Hindi, and Hinglish commands/replies." },
    [ordered]@{ id = "microphone_stt_and_tts"; status = "not_run"; note = "Actual microphone input and audible speech output." },
    [ordered]@{ id = "ui_grounding"; status = "not_run"; note = "Target ambiguity rejected; correct active window/control confirmed." },
    [ordered]@{ id = "multi_step_dependencies"; status = "not_run"; note = "Dependent steps do not run before prerequisites." },
    [ordered]@{ id = "postcondition_verification"; status = "not_run"; note = "Success is reported only when a postcondition is observed." },
    [ordered]@{ id = "provider_outage_unknown_answer"; status = "not_run"; note = "Offline factual retrieval returns honest unknown rather than guessing." },
    [ordered]@{ id = "memory_consent_and_opt_out"; status = "not_run"; note = "Consent defaults off; opt-out immediately blocks memory use." },
    [ordered]@{ id = "low_memory_stability"; status = "not_run"; note = "Observe responsiveness and crashes under the target device's actual RAM." }
)

$manualEvidenceEnvironment = "preflight_only"
$manualEvidenceCollectedAtUtc = $null
if ($CollectManualEvidence) {
    if ($environmentKind -eq "github_actions_runner") {
        Write-Warning "Manual evidence collection is disabled on GitHub Actions; collect it only on the target device."
    } elseif (-not $osSupported) {
        Write-Warning "Manual acceptance cannot proceed: this OS is below the current EXE runtime baseline."
        foreach ($item in $manualAcceptance) {
            $item.status = "block"
            $item.note = "Blocked before application testing because this OS is below the current runtime baseline."
        }
        $manualEvidenceEnvironment = "target_device_blocked_unsupported_os"
        $manualEvidenceCollectedAtUtc = [DateTime]::UtcNow.ToString("o")
    } elseif (-not $exeExists -or $exeSize -lt 100000) {
        Write-Warning "Manual acceptance cannot proceed: a valid EXE was not found."
        foreach ($item in $manualAcceptance) {
            $item.status = "block"
            $item.note = "Blocked because a valid EXE was not available."
        }
        $manualEvidenceEnvironment = "target_device_blocked_missing_exe"
        $manualEvidenceCollectedAtUtc = [DateTime]::UtcNow.ToString("o")
    } elseif ($packageManifestRequired -and $packageManifestStatus -ne "verified") {
        Write-Warning "Manual acceptance cannot proceed: the package manifest is missing or does not match this executable."
        foreach ($item in $manualAcceptance) {
            $item.status = "block"
            $item.note = "Blocked because the package manifest was not verified against this executable."
        }
        $manualEvidenceEnvironment = "target_device_blocked_package_manifest"
        $manualEvidenceCollectedAtUtc = [DateTime]::UtcNow.ToString("o")
    } elseif (-not $AttemptLaunchSmokeTest -or $launch.status -ne "pass") {
        if (-not $AttemptLaunchSmokeTest) {
            Write-Warning "Manual acceptance cannot proceed: run the harmless launch/clean-exit smoke test first."
            $launchBlockNote = "Blocked because the harmless launch/clean-exit smoke test was not run."
        } else {
            Write-Warning "Manual acceptance cannot proceed: the harmless launch/clean-exit smoke test did not pass."
            $launchBlockNote = "Blocked because the harmless launch/clean-exit smoke test did not pass."
        }
        foreach ($item in $manualAcceptance) {
            $item.status = "block"
            $item.note = $launchBlockNote
        }
        $manualEvidenceEnvironment = "target_device_blocked_launch_smoke"
        $manualEvidenceCollectedAtUtc = [DateTime]::UtcNow.ToString("o")
        if ($scriptExitCode -eq 0) { $scriptExitCode = 1 }
    } else {
        $manualEvidenceEnvironment = "target_device_user_entered"
        $manualEvidenceCollectedAtUtc = [DateTime]::UtcNow.ToString("o")
        Write-Host ""
        Write-Host "TARGET-DEVICE ACCEPTANCE: record only tests you actually performed."
        Write-Host "Allowed statuses: pass, fail, block, not_run. Blank keeps not_run."
        Write-Host "Do not enter passwords, API keys, private transcripts, or personal file contents."
        foreach ($item in $manualAcceptance) {
            Write-Host ""
            Write-Host ("Test: " + $item.id + ": " + $item.note)
            $enteredStatus = (Read-Host "Actual result [pass/fail/block/not_run; blank=not_run]").Trim().ToLowerInvariant()
            if ($enteredStatus -in @("pass", "fail", "block", "not_run")) {
                $item.status = $enteredStatus
            } else {
                $item.status = "not_run"
                Write-Warning "Unrecognized status; leaving this test not_run."
            }
            $enteredNote = (Read-Host "Short non-sensitive observation (required for pass/fail/block)").Trim()
            if ($enteredNote.Length -gt 240) {
                $enteredNote = $enteredNote.Substring(0, 240)
            }
            $noteWasRedacted = $false
            $credentialNotePattern = '(?i)((["'']?(password|passphrase|api[_ -]?key|access[_ -]?token|refresh[_ -]?token|client[_ -]?secret|secret[_ -]?key|private[_ -]?key|session[_ -]?token|oauth[_ -]?token|auth[_ -]?token|authorization)["'']?\s*[:=]\s*(?:""[^""]{1,}""|''[^'']{1,}''|[^\s""'',;}{]{1,}))|bearer\s+[A-Za-z0-9._~+/=-]{12,}|-----BEGIN .*PRIVATE KEY-----|sk-[A-Za-z0-9]{16,}|AKIA[0-9A-Z]{16}|gh[pousr]_[A-Za-z0-9]{20,}|xox[baprs]-[A-Za-z0-9-]{10,})'
            if ($enteredNote -match $credentialNotePattern) {
                $enteredNote = "[redacted: note matched a credential-like pattern]"
                $noteWasRedacted = $true
            }
            if (($item.status -in @("pass", "fail", "block")) -and ([string]::IsNullOrWhiteSpace($enteredNote) -or $noteWasRedacted)) {
                $item.status = "not_run"
                $item.note = "Result not recorded: pass/fail/block requires a usable non-sensitive observation."
                Write-Warning "Result left not_run because a usable non-sensitive observation is required."
            } else {
                $item.note = $enteredNote
            }
        }
    }
}

$manualStatuses = @($manualAcceptance | ForEach-Object { $_.status })
if ($manualStatuses -contains "fail") {
    $overall = "manual_acceptance_failed"
} elseif ($manualStatuses -contains "block") {
    $overall = "manual_acceptance_blocked"
} elseif ($manualStatuses -contains "not_run") {
    if ($manualEvidenceEnvironment -eq "preflight_only") {
        $overall = $overall
    } else {
        $overall = "manual_acceptance_pending"
    }
} elseif ($manualEvidenceEnvironment -eq "target_device_user_entered") {
    $overall = "manual_acceptance_passed_pending_review"
}

$report = [ordered]@{
    schema_version = 1
    phase_id = "M10.4"
    scope = $(if ($manualEvidenceEnvironment -eq "target_device_user_entered") { "target_device_manual_evidence_user_entered_not_independently_verified" } elseif ($manualEvidenceEnvironment -like "target_device_blocked_*") { "target_device_preflight_blocked" } else { "preflight_only_not_device_acceptance" })
    execution_environment = $environmentKind
    manual_evidence_environment = $manualEvidenceEnvironment
    manual_evidence_collected_at_utc = $manualEvidenceCollectedAtUtc
    collected_at_utc = [DateTime]::UtcNow.ToString("o")
    overall_status = $overall
    device = [ordered]@{
        os_caption = $osCaption
        os_version = $osVersionText
        os_build = $osBuild
        architecture = $architecture
        total_visible_memory_mb = $memoryMb
        memory_threshold = "not_defined_by_this_gate"
    }
    artifact = [ordered]@{
        file_name = $exeFileName
        exists = $exeExists
        size_bytes = $exeSize
        sha256 = $exeHash
    }
    package_manifest = [ordered]@{
        file_name = "package_manifest.json"
        required = $packageManifestRequired
        status = $packageManifestStatus
        source_commit = $packageManifestSourceCommit
        workflow_run_id = $packageManifestRunId
        expected_exe_sha256 = $packageManifestExpectedHash
        actual_exe_sha256 = $exeHash
    }
    launch_smoke_test = $launch
    checks = @($checks.ToArray())
    manual_acceptance = $manualAcceptance
    limitations = @(
        "This report is host preflight and optional clean-exit smoke evidence only.",
        "It does not prove microphone capture, audible TTS, real UI grounding, multi-step completion, or user-device support.",
        "Manual acceptance statuses are user-entered and are not independently verified by this script.",
        "A successful manual checklist still requires independent review and does not itself prove release readiness."
    )
}

try {
    $outputFullPath = [System.IO.Path]::GetFullPath($OutputPath)
    $outputDirectory = [System.IO.Path]::GetDirectoryName($outputFullPath)
    if (-not (Test-Path -LiteralPath $outputDirectory -PathType Container)) {
        New-Item -ItemType Directory -Force -Path $outputDirectory | Out-Null
    }
    $json = ConvertTo-Json -InputObject $report -Depth 8
    $utf8NoBom = New-Object System.Text.UTF8Encoding $false
    # Stage beside the destination so the final path is never left half-written.
    $temporaryOutputPath = Join-Path $outputDirectory (
        [System.IO.Path]::GetFileName($outputFullPath) + "." +
        [Guid]::NewGuid().ToString("N") + ".tmp"
    )
    try {
        [System.IO.File]::WriteAllText($temporaryOutputPath, $json + [Environment]::NewLine, $utf8NoBom)
        if (Test-Path -LiteralPath $outputFullPath -PathType Leaf) {
            [System.IO.File]::Replace($temporaryOutputPath, $outputFullPath, $null)
        } else {
            [System.IO.File]::Move($temporaryOutputPath, $outputFullPath)
        }
    } finally {
        if (Test-Path -LiteralPath $temporaryOutputPath -PathType Leaf) {
            Remove-Item -LiteralPath $temporaryOutputPath -Force -ErrorAction SilentlyContinue
        }
    }
    Write-Host ("M10.4 preflight report written: " + $outputFullPath)
    Write-Host ("Overall status: " + $overall)
    Write-Host ("Manual evidence environment: " + $manualEvidenceEnvironment)
    Write-Host ("Manual status counts: pass=" + @($manualAcceptance | Where-Object { $_.status -eq "pass" }).Count + ", fail=" + @($manualAcceptance | Where-Object { $_.status -eq "fail" }).Count + ", block=" + @($manualAcceptance | Where-Object { $_.status -eq "block" }).Count + ", not_run=" + @($manualAcceptance | Where-Object { $_.status -eq "not_run" }).Count)
    Write-Host "Manual evidence is user-entered and still requires independent review."
} catch {
    Write-Error ("Unable to write M10.4 preflight report: " + $_.Exception.GetType().Name)
    exit 1
}
exit $scriptExitCode
