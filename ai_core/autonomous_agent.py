"""
Project : Vyom AI
Version : 1.2
Module  : Autonomous Agent

Purpose:
    Persistent autonomous task coordinator.

Architecture:

    User instruction
          |
          v
    Session Memory
          |
          v
    Goal Compiler
          |
          v
    World State
          |
          v
       Brain
          |
          v
    Deep Reasoning
          |
          v
    Mission Planning
          |
          v
    Mission Runtime
          |
          v
    Capability / Tool Route
          |
          v
      ToolManager
          |
          v
       Result
          |
          v
    Observation / Verification
          |
          v
    Session Update
          |
          +------> Continue
          |
          +------> Retry
          |
          +------> Re-plan
          |
          +------> Complete

Important:

    - Existing ToolManager remains the actual executor.
    - GoalCompiler only understands/structures goals.
    - MissionPlanner only creates/normalizes plans.
    - MissionRuntime owns mission execution state.
    - ReasoningEngine remains the central reasoning layer.
    - DeepReasoner may enrich complex goals.
    - ObservationVerifier checks the actual computer state.
    - SkillBuilder does not execute arbitrary generated code.
    - Autonomous execution is limited by max_steps.
    - Security/core modification is not allowed here.
    - SessionMemory keeps the current conversational state.
    - Existing fast execution for simple commands is preserved.
    - Compound missions are controlled by MissionRuntime.
"""

import copy
import math
import re
import time
from typing import Any, Dict, Optional, List

from ai_core.brain import Brain
from ai_core.reasoning_engine import ReasoningEngine
from ai_core.goal_compiler import GoalCompiler
from ai_core.action_failure_policy import ActionFailurePolicy
from ai_core.action_risk_policy import ActionRiskPolicy
from ai_core.memory_learning_policy import attach_approved_memory_hints
from ai_core.mission_planner import MissionPlanner
from ai_core.mission_runtime import MissionRuntime

from tools.tool_manager import ToolManager

from ai_core.skill_builder import SkillBuilder

from memory.session_memory import SessionMemory

from ai_core.observation_verifier import ObservationVerifier
from ai_core.world_state import WorldStateModel
from windows_agent.ui_state_observer import UIStateObserver
from windows_agent.clipboard_manager import ClipboardManager
from windows_agent.screen_observer import ScreenObserver


class AutonomousAgent:

    def __init__(
        self,
        tool_manager: Optional[ToolManager] = None,
        brain: Optional[Brain] = None,
        reasoning_engine: Optional[ReasoningEngine] = None,
        max_steps: int = 10
    ):

        # =========================================================
        # COMPONENTS
        # =========================================================

        self.tool_manager = (
            tool_manager
            if tool_manager is not None
            else ToolManager()
        )

        self.brain = (
            brain
            if brain is not None
            else Brain()
        )

        self.reasoning_engine = (
            reasoning_engine
            if reasoning_engine is not None
            else ReasoningEngine()
        )

        # =========================================================
        # GOAL-CENTRIC ARCHITECTURE
        # =========================================================

        # ReasoningEngine owns the canonical GoalCompiler. Reuse that exact
        # instance so goal compilation, contextual compilation, and deep
        # reasoning cannot drift into separate compiler state.
        self.goal_compiler = self.reasoning_engine.goal_compiler

        self.mission_planner = MissionPlanner(
            max_steps=max_steps
        )

        # =========================================================
        # MISSION RUNTIME
        # =========================================================

        self.mission_runtime = MissionRuntime(
            max_retries=2,
            max_steps=max_steps
        )

        # =========================================================
        # CAPABILITY BUILDING
        # =========================================================

        self.skill_builder = SkillBuilder()

        # =========================================================
        # OBSERVATION / VERIFICATION
        # =========================================================

        self.verifier = ObservationVerifier()

        self.world_state = WorldStateModel(
            ui_observer=UIStateObserver(),
            clipboard_manager=ClipboardManager(),
            screen_observer=ScreenObserver(),
        )

        # =========================================================
        # SESSION MEMORY
        # =========================================================

        self.context = SessionMemory()

        # Set by the app entry point; the policy projects safe preferences only.
        self.user_memory_store = None

        # =========================================================
        # SAFETY
        # =========================================================

        self.max_steps = max(
            1,
            int(max_steps)
        )

        # =========================================================
        # BACKWARD-COMPATIBLE TASK STATE
        # =========================================================

        self.current_goal = ""

        self.task_history: List[
            Dict[str, Any]
        ] = []

        self.step_count = 0

        self.active = False

        # =========================================================
        # CURRENT COMPILED GOAL
        # =========================================================

        self.current_compilation: Dict[
            str,
            Any
        ] = {}

        # A hard-to-reverse plan is held in-session until an explicit answer.
        # The plan is never started in MissionRuntime before confirmation.
        self.pending_action_confirmation: Optional[Dict[str, Any]] = None

    # =============================================================
    # RESULT CHECK
    # =============================================================

    def _result_is_successful(
        self,
        result
    ) -> bool:

        if result is None:
            return False

        if isinstance(
            result,
            dict
        ):

            if "success" in result:

                return bool(
                    result.get(
                        "success"
                    )
                )

            if "error" in result:

                return False

            return True

        if isinstance(
            result,
            bool
        ):

            return result

        text = str(
            result
        ).strip().lower()

        if not text:
            return False

        failure_phrases = [
            "error",
            "failed",
            "failure",
            "could not",
            "not found",
            "invalid",
            "don't understand",
            "do not understand",
            "no tool available",
            "unable to",
            "exception"
        ]

        for phrase in failure_phrases:

            if phrase in text:

                return False

        return True

    def _context_with_approved_memory_hints(self, context):
        """Attach only allow-listed preference hints; a store failure grants none."""
        store = getattr(self, "user_memory_store", None)
        records = []
        if store is not None:
            try:
                records = store.load_usable()
            except Exception:
                # Memory is optional. An unreadable store cannot influence reasoning.
                records = []
        return attach_approved_memory_hints(context, records)

    # =============================================================
    # GOAL COMPILATION
    # =============================================================

    def _compile_goal(
        self,
        goal: str,
        intent: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:

        try:

            context_snapshot = self._context_with_approved_memory_hints(
                self.context.snapshot()
            )

            compilation = (
                self.goal_compiler.compile(
                    goal=goal,
                    intent=intent,
                    context=context_snapshot
                )
            )

            if isinstance(
                compilation,
                dict
            ):

                self.current_compilation = (
                    compilation
                )

                return compilation

        except Exception as error:

            compilation = {
                "success": False,
                "understood": False,
                "goal": goal,
                "objective": goal,
                "suggested_intents": [],
                "sub_goals": [],
                "requires_new_capability": True,
                "reason": (
                    "GoalCompiler failed."
                ),
                "error": str(error)
            }

            self.current_compilation = (
                compilation
            )

            return compilation

        compilation = {
            "success": False,
            "understood": False,
            "goal": goal,
            "objective": goal,
            "suggested_intents": [],
            "sub_goals": [],
            "requires_new_capability": True,
            "reason": (
                "GoalCompiler returned "
                "an invalid result."
            )
        }

        self.current_compilation = (
            compilation
        )

        return compilation

    # =============================================================
    # GET SAFE COMPILED INTENT
    # =============================================================

    def _get_compiled_intent(
        self,
        compilation: Optional[
            Dict[str, Any]
        ]
    ) -> Optional[Dict[str, Any]]:

        if not isinstance(
            compilation,
            dict
        ):

            return None

        suggested = compilation.get(
            "suggested_intents",
            []
        )

        if not isinstance(
            suggested,
            list
        ):

            return None

        if len(suggested) != 1:

            return None

        candidate = suggested[0]

        if not isinstance(
            candidate,
            dict
        ):

            return None

        intent_name = str(
            candidate.get(
                "intent",
                ""
            )
        ).strip()

        target = str(
            candidate.get(
                "target",
                ""
            )
        ).strip()

        if (
            intent_name
            and
            target
        ):

            return {
                "intent": intent_name,
                "target": target,
                "source": candidate.get(
                    "source",
                    "goal_compiler"
                )
            }

        return None

    # =============================================================
    # UPDATE SESSION CONTEXT FROM INTENT
    # =============================================================

    def _update_context_from_intent(
        self,
        intent: Optional[Dict[str, Any]]
    ):

        if not isinstance(
            intent,
            dict
        ):

            return

        intent_name = intent.get(
            "intent"
        )

        target = intent.get(
            "target"
        )

        if target:

            self.context.set_current_target(
                target
            )

        if intent_name == "open":

            if target:

                self.context.set_current_app(
                    target
                )

        elif intent_name in (
            "open_file",
            "search_file",
            "search_and_open_file"
        ):

            if target:

                self.context.set_current_file(
                    target
                )

        elif intent_name == "close_app":

            if target:

                self.context.set_current_app(
                    target
                )

    # =============================================================
    # CREATE FALLBACK PLAN
    # =============================================================

    def _create_fallback_plan(
        self,
        goal: str,
        analysis: Optional[
            Dict[str, Any]
        ],
        route: Optional[
            Dict[str, Any]
        ],
        compilation: Optional[
            Dict[str, Any]
        ]
    ) -> List[
        Dict[str, Any]
    ]:

        try:

            plan = self.mission_planner.plan(
                goal=goal,
                analysis=(
                    analysis
                    if isinstance(
                        analysis,
                        dict
                    )
                    else {}
                ),
                compiled_goal=(
                    compilation
                    if isinstance(
                        compilation,
                        dict
                    )
                    else {}
                ),
                route=(
                    route
                    if isinstance(
                        route,
                        dict
                    )
                    else {}
                )
            )

            if isinstance(
                plan,
                list
            ):

                return plan

        except Exception as error:

            self.task_history.append(
                {
                    "stage": "mission_planner",
                    "error": str(error)
                }
            )

        return []

    # =============================================================
    # EXECUTE ONE PLAN STEP
    # =============================================================

    def _execute_step(
        self,
        step
    ) -> Dict[str, Any]:

        if not isinstance(
            step,
            dict
        ):

            return {
                "success": False,
                "stage": "invalid_step",
                "message": (
                    "Invalid autonomous plan step."
                )
            }

        if self.step_count >= self.max_steps:

            return {
                "success": False,
                "stage": "safety_limit",
                "message": (
                    "Autonomous step limit reached."
                )
            }

        self.step_count += 1

        current_intent = step.get(
            "intent"
        )

        step_type = step.get(
            "type",
            ""
        )

        # Generic Action Schema steps execute only through the registered
        # capability provider. They are never converted into legacy intents.
        if step_type == "action":
            self.context.record_action(
                {
                    "type": "action",
                    "action": step,
                    "step": step,
                }
            )
            try:
                result = self.capability_executor.execute(step)
            except Exception as error:
                result = {
                    "success": False,
                    "stage": "capability_execution_error",
                    "error": str(error),
                }

            verification = (
                result.get("verification", {})
                if isinstance(result, dict)
                else {}
            )
            verified = bool(
                isinstance(verification, dict)
                and verification.get("verified", False)
            )
            if isinstance(result, dict) and result.get("success") and not verified:
                # Provider-level verification is part of the generic
                # capability contract; do not claim success without it.
                result = dict(result)
                result["success"] = False
                result["stage"] = "verification_failed"
                verification = dict(verification)
                verification.setdefault(
                    "reason",
                    "Generic capability returned success without verification."
                )

            successful = bool(
                isinstance(result, dict)
                and result.get("success")
                and verified
            )
            self.context.record_result(result, successful)
            self.world_state.record_execution(
                action={"type": "action", "action": step, "step": step},
                result=result,
                verification=verification,
            )
            self.task_history.append({
                "step": self.step_count,
                "type": "action",
                "action": step,
                "result": result,
                "verified": verified,
                "verification": verification,
                "result_success": bool(
                    result.get("success")
                ) if isinstance(result, dict) else False,
            })

            if successful:
                action_name = str(step.get("action") or "").strip().lower()
                target = str(step.get("target") or "").strip()
                if action_name in {"open_application", "open_file"} and target:
                    self.context.set_current_target(target)
                    if action_name == "open_application":
                        self.context.set_current_app(target)
                    else:
                        self.context.set_current_file(target)
                return {
                    "success": True,
                    "stage": "verified",
                    "result": result,
                    "verification": verification,
                    "step": self.step_count,
                }

            return {
                "success": False,
                "stage": "verification_failed" if result.get("stage") == "verification_failed" else "execution_failed",
                "result": result,
                "verification": verification,
                "step": self.step_count,
            }

        current_intent = step.get(
            "intent"
        )

        step_type = step.get(
            "type",
            ""
        )

        # =========================================================
        # CAPABILITY ROUTES
        # =========================================================

        if step_type in (
            "use_capability",
            "request_new_capability"
        ):

            return {
                "success": False,
                "stage": "capability_route",
                "message": (
                    "This plan step requires "
                    "a capability route."
                ),
                "step": step
            }

        # =========================================================
        # INVALID EXECUTION INTENT
        # =========================================================

        if not isinstance(
            current_intent,
            dict
        ):

            return {
                "success": False,
                "stage": "invalid_intent",
                "message": (
                    "The execution step does not "
                    "contain a valid intent."
                ),
                "step": step
            }

        intent_name = str(
            current_intent.get(
                "intent",
                ""
            )
        ).strip()

        intent_target = str(
            current_intent.get(
                "target",
                ""
            )
        ).strip()

        if not intent_name:

            return {
                "success": False,
                "stage": "invalid_intent",
                "message": (
                    "Execution intent is missing."
                ),
                "step": step
            }

        _ = intent_target

        # =========================================================
        # RECORD ACTION
        # =========================================================

        self.context.record_action(
            {
                "type": step_type,
                "intent": current_intent,
                "step": step
            }
        )

        # =========================================================
        # EXECUTE THROUGH TOOL MANAGER
        # =========================================================

        try:

            result = self.tool_manager.execute(
                current_intent
            )

        except Exception as error:

            result = {
                "success": False,
                "error": str(error)
            }

            self.context.record_result(
                result,
                False
            )

            history_item = {
                "step": self.step_count,
                "type": step_type,
                "intent": current_intent,
                "result": result,
                "verified": False,
                "result_success": False
            }

            self.task_history.append(
                history_item
            )

            return {
                "success": False,
                "stage": "execution_error",
                "error": str(error),
                "step": step
            }

        # =========================================================
        # BASIC RESULT VERIFICATION
        # =========================================================

        result_successful = (
            self._result_is_successful(
                result
            )
        )

        # =========================================================
        # OBSERVATION / ACTUAL COMPUTER STATE VERIFICATION
        # =========================================================

        verification = {}

        verified = False

        try:

            verification = (
                self.verifier.verify(
                    current_intent,
                    result
                )
            )

            if isinstance(
                verification,
                dict
            ):

                verified = bool(
                    verification.get(
                        "verified",
                        False
                    )
                )

            else:

                verification = {
                    "verified": False,
                    "state": (
                        "invalid_verification_result"
                    ),
                    "reason": (
                        "ObservationVerifier returned "
                        "an invalid result."
                    )
                }

                verified = False

        except Exception as error:

            verification = {
                "verified": False,
                "state": "verification_error",
                "reason": (
                    "Observation verification failed."
                ),
                "error": str(error)
            }

            verified = False

        # =========================================================
        # FINAL STEP SUCCESS
        # =========================================================

        successful = (
            result_successful
            and
            verified
        )

        self.context.record_result(
            result,
            successful
        )

        # =========================================================
        # UPDATE CURRENT CONTEXT
        # =========================================================

        if successful:
            self._update_context_from_intent(current_intent)

        # =========================================================
        # HISTORY
        # =========================================================

        self.world_state.record_execution(
            action={
                "type": step_type,
                "intent": current_intent,
                "step": step,
            },
            result=result,
            verification=verification,
        )

        history_item = {
            "step": self.step_count,
            "type": step_type,
            "intent": current_intent,
            "result": result,
            "verified": verified,
            "verification": verification,
            "result_success": result_successful
        }

        self.task_history.append(
            history_item
        )

        # =========================================================
        # PENDING SELECTION DETECTION
        # =========================================================

        if isinstance(
            result,
            str
        ):

            result_lower = result.lower()

            if (
                "multiple items found"
                in result_lower
                or
                "please select a number"
                in result_lower
            ):

                self.context.set_pending_selection(
                    target=self.context.current_target,
                    options=[]
                )

        elif isinstance(
            result,
            dict
        ):

            if (
                result.get(
                    "multiple"
                )
                or
                result.get(
                    "requires_selection"
                )
            ):

                options = result.get(
                    "options",
                    []
                )

                if not isinstance(
                    options,
                    list
                ):

                    options = []

                self.context.set_pending_selection(
                    target=self.context.current_target,
                    options=options
                )

        # =========================================================
        # SUCCESS
        # =========================================================

        if successful:

            return {
                "success": True,
                "stage": "verified",
                "result": result,
                "verification": verification,
                "step": self.step_count
            }

        # =========================================================
        # VERIFICATION FAILURE
        # =========================================================

        if (
            result_successful
            and
            not verified
        ):

            return {
                "success": False,
                "stage": "verification_failed",
                "result": result,
                "verification": verification,
                "step": self.step_count
            }

        # =========================================================
        # FAILURE
        # =========================================================

        return {
            "success": False,
            "stage": "execution_failed",
            "result": result,
            "verification": verification,
            "step": self.step_count
        }

    @staticmethod
    def _is_fresh_world_observation(
        snapshot: Any,
        *,
        now: Optional[float] = None,
        max_age_seconds: float = 10.0,
        future_tolerance_seconds: float = 2.0,
        require_live_ui: bool = False,
    ) -> bool:
        """Validate snapshot freshness, optionally requiring usable live UI evidence."""
        if not isinstance(snapshot, dict) or snapshot.get("observation_error"):
            return False

        captured_at = snapshot.get("timestamp")
        if isinstance(captured_at, bool) or not isinstance(captured_at, (int, float)):
            return False

        current = time.time() if now is None else float(now)
        captured_at = float(captured_at)
        if not math.isfinite(current) or not math.isfinite(captured_at):
            return False

        age = current - captured_at
        if age < -future_tolerance_seconds or age > max_age_seconds:
            return False

        # A fresh outer snapshot must not disguise old or internally mixed UI
        # evidence. A foreground switch during capture makes the observation
        # unsafe for re-planning even when both timestamps are recent.
        # UI providers from older versions may omit their own timestamp, so
        # validate it when present instead of rejecting the compatibility case.
        ui = snapshot.get("ui")
        # Re-planning desktop actions requires a live UI observation, not just
        # a fresh wrapper timestamp or cached process/session context. Keep the
        # default permissive for summary-only legacy callers; the re-plan gate
        # opts into this stricter contract explicitly.
        if require_live_ui and (
            not isinstance(ui, dict) or ui.get("available") is not True
        ):
            return False
        if isinstance(ui, dict) and ui.get("coherent") is False:
            return False
        if isinstance(ui, dict) and ui.get("available") is True:
            ui_timestamp = ui.get("timestamp")
            # The strict mission re-plan path requires evidence that this UI
            # was actually observed recently; "available" alone is not enough.
            if require_live_ui and ui_timestamp is None:
                return False
            if ui_timestamp is not None:
                if isinstance(ui_timestamp, bool) or not isinstance(ui_timestamp, (int, float)):
                    return False
                ui_timestamp = float(ui_timestamp)
                if not math.isfinite(ui_timestamp):
                    return False
                ui_age = current - ui_timestamp
                if ui_age < -future_tolerance_seconds or ui_age > max_age_seconds:
                    return False

        return True

    def _observe_cycle(
        self,
        *,
        phase: str,
        step: Optional[Dict[str, Any]] = None,
        result: Any = None,
        verification: Optional[Dict[str, Any]] = None,
        include_clipboard: bool = False,
    ) -> Dict[str, Any]:
        """Capture a fresh, serializable world/context observation.

        Observation is deliberately provider-agnostic. UI/file/process details
        remain owned by WorldState and platform capabilities; this method only
        creates the stable boundary used by the autonomous loop.
        """
        try:
            snapshot = self.world_state.snapshot(
                self.context.snapshot(),
                mission_state=self.mission_runtime.snapshot(),
                include_ui=True,
                include_clipboard=include_clipboard,
            )
        except Exception as error:
            snapshot = {
                "observation_error": str(error),
                "mission_state": self.mission_runtime.snapshot(),
            }

        observation = {
            "timestamp": (
                snapshot.get("timestamp", time.time())
                if isinstance(snapshot, dict)
                else time.time()
            ),
            "phase": str(phase or ""),
            "step_id": (step or {}).get("id") if isinstance(step, dict) else None,
            "step_type": (step or {}).get("type") if isinstance(step, dict) else None,
            "result": result,
            "verification": verification or {},
            "world_state": snapshot,
        }

        try:
            self.world_state.record_observation(observation)
            if isinstance(snapshot, dict):
                # Include the observation just recorded. History entries are
                # compact summaries, so this cannot create recursive snapshots.
                snapshot["observation_history"] = [
                    dict(item) for item in self.world_state.observation_history
                ]
                self.world_state.last_snapshot = snapshot
        except Exception:
            # Observation persistence must never break execution.
            pass
        return observation

    @staticmethod
    def _recovery_observation_summary(observation: Any) -> Dict[str, Any]:
        """Return a small, non-content-bearing summary of a recovery observation."""
        world = observation.get("world_state") if isinstance(observation, dict) else None
        world = world if isinstance(world, dict) else {}
        fresh = AutonomousAgent._is_fresh_world_observation(world)

        def entity_summary(value: Any) -> Dict[str, Any]:
            if not isinstance(value, dict):
                return {}
            return {
                key: str(value[key])[:120]
                for key in ("name", "title", "control_type", "automation_id")
                if isinstance(value.get(key), str) and value.get(key)
            }

        ui = world.get("ui") if isinstance(world.get("ui"), dict) else {}
        return {
            "phase": str(observation.get("phase") or "after_failure"),
            "timestamp": world.get("timestamp"),
            "fresh": fresh,
            "observation_error": str(world.get("observation_error") or "")[:240],
            "ui_available": ui.get("available") is True,
            "retry_ready": bool(fresh and ui.get("available") is True),
            "current_window": entity_summary(world.get("current_window")),
            "focused_control": entity_summary(world.get("focused_control")),
        }

    def _record_step_failure(
        self,
        step: Dict[str, Any],
        result: Dict[str, Any],
        *,
        retry_observation_fresh: bool = False,
    ):
        """Record a failure; a pre-dispatch retry requires a fresh recovery snapshot."""
        policy = ActionFailurePolicy.classify(result, step)
        policy = dict(policy)
        policy["schema_version"] = "m6.1"

        # Classification alone is not enough: an observation must be captured
        # after the failure and validated before a retry can be scheduled.
        if policy.get("retry_same_action") is True and retry_observation_fresh is not True:
            policy.update({
                "category": "recovery_observation_unavailable",
                "response_stage": "recovery_observation_unavailable",
                "user_message": (
                    "The action was rejected before dispatch, but Vyom could not "
                    "confirm a fresh computer state. It stopped without retrying."
                ),
                "retry_same_action": False,
                "stop_mission": True,
                "reobserve_before_retry": False,
            })

        if isinstance(result, dict):
            result["failure_policy"] = policy

        nested_result = result.get("result") if isinstance(result, dict) else None
        if nested_result is None:
            nested_result = result
        verification = result.get("verification") if isinstance(result, dict) else None
        if not isinstance(verification, dict) and isinstance(nested_result, dict):
            verification = nested_result.get("verification")
        reason = (
            str(result.get("stage") or "execution_failed")
            if isinstance(result, dict)
            else "execution_failed"
        )

        retry_available = self.mission_runtime.mark_failed(
            step_id=str(step.get("id") or ""),
            result=nested_result,
            reason=reason,
            verification=verification if isinstance(verification, dict) else {},
            retryable=policy.get("retry_same_action") is True,
            failure_policy=policy,
            stop_mission=policy.get("stop_mission") is True,
        )
        if self.task_history and isinstance(self.task_history[-1], dict):
            self.task_history[-1]["failure_policy"] = policy
        return bool(retry_available and policy.get("retry_same_action") is True), policy

    def _failure_policy_response(
        self,
        goal: str,
        step: Dict[str, Any],
        result: Dict[str, Any],
        policy: Dict[str, Any],
        recovery_observation: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Stop safely and require an explicit response for uncertain side effects."""
        self.active = False
        self.context.mark_failed()
        uncertain = str(policy.get("category") or "").strip().lower() in {
            "outcome_uncertain", "unknown_outcome"
        }
        return {
            "success": False,
            "status": "needs_confirmation" if uncertain else "failed",
            "stage": "recovery_confirmation_required" if uncertain else str(
                policy.get("response_stage") or "outcome_unverified"
            ),
            "message": str(policy.get("user_message") or "The action could not be safely recovered."),
            "requires_user_input": uncertain,
            "recovery_options": (
                ["already_applied", "not_applied_retry", "cancel"]
                if uncertain else []
            ),
            "failure_policy": dict(policy),
            "recovery_observation": recovery_observation or {},
            "result": result.get("result") if isinstance(result, dict) else result,
            "step": step,
            "goal": goal,
            "history": self.task_history,
            "mission": self.mission_runtime.snapshot(),
            "context": self.context.snapshot(),
        }

    def _unverified_completion_response(
        self,
        goal: str,
        step: Dict[str, Any],
        result: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Require recovery confirmation if executor success failed its postcondition gate."""
        observation = self._observe_cycle(
            phase="after_failure",
            step=step,
            result=result.get("result") if isinstance(result, dict) else result,
            verification=result.get("verification") if isinstance(result, dict) else {},
        )
        summary = self._recovery_observation_summary(observation)
        policy = {
            "schema_version": "m6.4",
            "category": "outcome_uncertain",
            "response_stage": "recovery_confirmation_required",
            "retry_same_action": False,
            "stop_mission": True,
            "requires_user_input": True,
            "reobserve_before_retry": False,
            "user_message": (
                "The executor reported success, but Vyom could not verify the "
                "action's postcondition. It stopped without repeating the action."
            ),
        }
        failed_result = {
            "success": False,
            "stage": "verification_failed",
            "message": policy["user_message"],
            "result": result.get("result") if isinstance(result, dict) else result,
            "verification": result.get("verification") if isinstance(result, dict) else {},
        }
        return self._failure_policy_response(
            goal=goal,
            step=step,
            result=failed_result,
            policy=policy,
            recovery_observation=summary,
        )

    @staticmethod
    def _recovery_confirmation_kind(text: Any) -> str:
        """Require an explicit statement about the uncertain outcome; bare yes/no is not enough."""
        value = str(text or "").strip().lower()
        value = " ".join(value.replace("’", "'").split())
        if not value:
            return "unclear"

        cancel_phrases = (
            "cancel recovery", "cancel this", "don't retry", "do not retry",
            "stop mission", "stop here", "leave it", "forget it", "cancel",
            "rehne do", "rahane do", "rahne do", "rahenedo", "rehne do vyom",
            "mat karo", "rok do", "ruko", "रहने दो", "मत करो",
            "रोक दो", "रुक जाओ", "रद्द करो",
        )
        if any(phrase in value for phrase in cancel_phrases):
            return "cancelled"

        no_effect_phrases = (
            "did not happen", "didn't happen", "not happened",
            "was not sent", "wasn't sent", "not sent", "did not send",
            "didn't send", "not submitted", "did not submit",
            "didn't submit", "did not take effect", "not applied",
            "nahi hua", "nahin hua", "nahi gaya", "nahin gaya",
            "send nahi hua", "bheja nahi gaya", "submit nahi hua",
            "नहीं हुआ", "नही हुआ", "नहीं गया", "नहीं भेजा", "भेजा नहीं",
            "सबमिट नहीं हुआ",
        )
        retry_phrases = (
            "retry", "try again", "again", "dobara", "fir se", "phir se",
            "ek baar aur", "फिर से", "दोबारा", "पुनः", "पुनः प्रयास",
        )
        if any(phrase in value for phrase in no_effect_phrases):
            if any(phrase in value for phrase in retry_phrases):
                return "retry"
            return "not_applied"

        already_applied_phrases = (
            "already happened", "it happened", "already sent", "sent already",
            "it was sent", "it worked", "already done", "it is done",
            "it has been done", "ho gaya", "ho chuka", "ho chuki",
            "bhej diya", "send ho gaya", "submit ho gaya", "kar diya tha",
            "complete ho gaya", "pehle hi ho gaya",
            "हो गया", "हो चुका", "हो चुकी", "भेज दिया", "पहले ही हो गया",
            "पहले ही भेज दिया", "सबमिट हो गया", "काम हो गया",
        )
        if any(phrase in value for phrase in already_applied_phrases):
            return "already_applied"

        return "unclear"

    def handle_recovery_confirmation(self, message: Any) -> Optional[Dict[str, Any]]:
        """Handle replies while a replay lock is active, before normal command routing."""
        lock = self.mission_runtime.snapshot().get("replay_lock")
        if not isinstance(lock, dict) or lock.get("active") is not True:
            return None

        kind = self._recovery_confirmation_kind(message)
        if kind == "already_applied":
            resolved = self.mission_runtime.resolve_uncertain_outcome("already_applied")
            self.active = False
            self.context.mark_failed()
            return {
                "handled": True,
                "kind": "already_applied" if resolved else "unclear",
                "stage": "recovery_resolved_applied" if resolved else "recovery_confirmation_required",
                "success": False,
            }

        if kind == "cancelled":
            resolved = self.mission_runtime.resolve_uncertain_outcome("cancelled")
            self.active = False
            self.context.mark_failed()
            return {
                "handled": True,
                "kind": "cancelled" if resolved else "unclear",
                "stage": "recovery_cancelled" if resolved else "recovery_confirmation_required",
                "success": False,
            }

        if lock.get("runtime_record_available") is False:
            if kind == "not_applied":
                # The plan is deliberately not restored after restart. A clear
                # user statement that the uncertain action did not happen may
                # dismiss the stale blocker, but it must never authorize replay.
                resolved = self.mission_runtime.resolve_uncertain_outcome("cancelled")
                self.active = False
                self.context.mark_failed()
                return {
                    "handled": True,
                    "kind": "not_applied_cancelled" if resolved else "unclear",
                    "stage": "recovery_cancelled" if resolved else "recovery_confirmation_required",
                    "success": False,
                    "resolution": (
                        "user_confirmed_not_applied_cancelled_without_replay"
                        if resolved else "unresolved"
                    ),
                    "retry_performed": False,
                }
            return {
                "handled": True,
                "kind": "restart_retry_unavailable",
                "stage": "recovery_confirmation_required",
                "success": False,
                "recovery_lock_category": lock.get("category"),
                "retry_hint": (
                    "The recovery marker was restored after restart, but the original "
                    "mission plan was not stored. Retry is disabled; inspect the current "
                    "state and confirm already happened or cancel recovery."
                ),
            }

        if kind != "retry":
            return {
                "handled": True,
                "kind": "unclear",
                "stage": "recovery_confirmation_required",
                "success": False,
                "retry_hint": "A plain yes/no is not explicit enough.",
            }

        step = self.mission_runtime.get_step(str(lock.get("step_id") or ""))
        observation = self._observe_cycle(
            phase="recovery_confirmation",
            step=step,
            result=None,
        )
        summary = self._recovery_observation_summary(observation)
        if summary.get("retry_ready") is not True:
            return {
                "handled": True,
                "kind": "observation_unavailable",
                "stage": "recovery_confirmation_required",
                "success": False,
                "recovery_observation": summary,
            }

        if not self.mission_runtime.unblock(allow_replay_after_confirmation=True):
            return {
                "handled": True,
                "kind": "observation_unavailable",
                "stage": "recovery_confirmation_required",
                "success": False,
                "recovery_observation": summary,
            }

        self.active = True
        resumed = self._continue_replanned_mission(
            goal=self.current_goal or self.mission_runtime.goal,
            intent=None,
            analysis={},
            compilation=self.current_compilation,
            route={"route": "mission"},
        )
        return {
            "handled": True,
            "kind": "retry_result",
            "stage": (
                "recovery_retry_completed"
                if isinstance(resumed, dict) and resumed.get("success") is True
                else resumed.get("stage", "recovery_retry_failed")
                if isinstance(resumed, dict)
                else "recovery_retry_failed"
            ),
            "success": bool(isinstance(resumed, dict) and resumed.get("success") is True),
            "execution_result": resumed if isinstance(resumed, dict) else {},
            "recovery_observation": summary,
        }

    @staticmethod
    def _pre_dispatch_confirmation_choice(reply: str) -> str:
        value = str(reply or "").strip().lower()
        value = re.sub(r"[.,!?;:،؟।]+", " ", value)
        value = " ".join(value.split())
        confirm_phrases = {
            "yes", "yes confirm", "confirm", "confirm action",
            "proceed", "proceed with action", "go ahead", "do it",
            "haan", "han", "haan confirm", "haan confirm karo", "haan karo",
            "ha", "ha karo", "kar do", "aage badho",
            "हाँ", "हां", "हाँ पुष्टि करें", "पुष्टि करो", "आगे बढ़ो", "कर दो",
        }
        cancel_phrases = {
            "no", "cancel", "cancel action", "stop", "cancel karo",
            "radd", "radd karo", "nahi", "nahin", "mat karo",
            "नहीं", "नही", "रद्द", "रद्द करो", "मत करो", "रोक दो", "कैंसल",
        }
        if value in confirm_phrases:
            return "confirm"
        if value in cancel_phrases:
            return "cancel"
        return ""

    @staticmethod
    def _action_confirmation_response(pending: Dict[str, Any]) -> Dict[str, Any]:
        risk = pending.get("risk_assessment")
        risk = risk if isinstance(risk, dict) else {}
        return {
            "success": False,
            "status": "needs_confirmation",
            "stage": "action_confirmation_required",
            "message": str(pending.get("prompt") or (
                "A potentially irreversible action is waiting for explicit confirmation. "
                "Reply 'confirm action' or 'cancel action'."
            )),
            "requires_user_input": True,
            "risk_assessment": {
                "risk_level": risk.get("risk_level", "high"),
                "summary": str(risk.get("summary") or "high-impact operation"),
                "step_ids": list(risk.get("step_ids") or []),
            },
            "goal": str(pending.get("goal") or ""),
        }

    # =============================================================
    # RUN MISSION THROUGH RUNTIME
    # =============================================================

    def _run_mission(
        self,
        goal: str,
        plan: List[
            Dict[str, Any]
        ],
        intent: Optional[
            Dict[str, Any]
        ],
        analysis: Optional[
            Dict[str, Any]
        ],
        compilation: Optional[
            Dict[str, Any]
        ],
        route: Optional[
            Dict[str, Any]
        ],
        pre_dispatch_confirmed: bool = False,
    ) -> Dict[str, Any]:

        if not plan:

            self.active = False

            self.context.mark_failed()

            return {
                "success": False,
                "stage": "empty_plan",
                "message": (
                    "I understood the goal, "
                    "but there is no execution "
                    "step available yet."
                ),
                "goal": goal,
                "analysis": analysis,
                "goal_compilation": compilation,
                "context": self.context.snapshot()
            }

        if not pre_dispatch_confirmed:
            risk_assessment = ActionRiskPolicy.assess_plan(plan)
            if risk_assessment.get("requires_confirmation") is True:
                try:
                    held_plan = copy.deepcopy(plan)
                except Exception:
                    self.active = False
                    return {
                        "success": False,
                        "status": "needs_confirmation",
                        "stage": "action_confirmation_required",
                        "message": (
                            "A high-impact step was detected, but its plan could not be "
                            "safely held. No step was executed; please restate the task."
                        ),
                        "requires_user_input": True,
                        "risk_assessment": {
                            "risk_level": risk_assessment.get("risk_level", "high"),
                            "summary": risk_assessment.get("summary", ""),
                        },
                    }

                summary = str(risk_assessment.get("summary") or "a potentially irreversible action")
                prompt = (
                    "इस mission में ऐसा step है जिसे वापस लेना कठिन या विनाशकारी हो सकता है: "
                    f"{summary}। अभी कोई action execute नहीं हुआ है। "
                    "आगे बढ़ने के लिए 'confirm action' लिखें; रोकने के लिए 'cancel action' लिखें।"
                )
                pending = {
                    "goal": str(goal or ""),
                    "plan": held_plan,
                    "intent": copy.deepcopy(intent) if isinstance(intent, dict) else None,
                    "analysis": analysis,
                    "compilation": compilation,
                    "route": route,
                    "risk_assessment": risk_assessment,
                    "prompt": prompt,
                }
                self.pending_action_confirmation = pending
                self.active = False
                self.task_history.append({
                    "stage": "action_confirmation_required",
                    "goal": str(goal or ""),
                    "risk_level": risk_assessment.get("risk_level", "high"),
                    "step_ids": list(risk_assessment.get("step_ids") or []),
                    "executed": False,
                })
                return self._action_confirmation_response(pending)

        # =========================================================
        # START MISSION RUNTIME
        # =========================================================

        self._observe_cycle(phase="before_mission", result=None)

        runtime_snapshot = (
            self.mission_runtime.start(
                goal=goal,
                plan=plan
            )
        )

        if not isinstance(
            runtime_snapshot,
            dict
        ):

            self.active = False

            self.context.mark_failed()

            return {
                "success": False,
                "stage": "mission_runtime_start_error",
                "message": (
                    "Mission Runtime could not "
                    "start the mission."
                ),
                "goal": goal,
                "context": self.context.snapshot()
            }

        # =========================================================
        # MISSION LOOP
        # =========================================================

        while (
            self.step_count
            < self.max_steps
        ):

            # -----------------------------------------------------
            # Re-plan requested
            # -----------------------------------------------------

            if self.mission_runtime.needs_replan():

                break

            # -----------------------------------------------------
            # Get next dependency-ready step.
            # -----------------------------------------------------

            step = (
                self.mission_runtime.get_next_step()
            )

            # -----------------------------------------------------
            # Runtime finished.
            # -----------------------------------------------------

            if step is None:

                runtime = (
                    self.mission_runtime.snapshot()
                )

                state = runtime.get(
                    "mission_state"
                )

                if state == "completed":

                    self.active = False

                    self.context.mark_completed()

                    last_result = None

                    if self.task_history:

                        last_result = (
                            self.task_history[-1]
                            .get(
                                "result"
                            )
                        )

                    final_stage = "completed"
                    execution_history = [
                        item
                        for item in self.task_history
                        if isinstance(item, dict)
                        and item.get("stage") != "observation"
                    ]
                    if execution_history:
                        last_history = execution_history[-1]
                        if bool(last_history.get("verified", False)):
                            final_stage = "verified"

                    return {
                        "success": True,
                        "stage": final_stage,
                        "result": last_result,
                        "goal": goal,
                        "goal_compilation": compilation,
                        "analysis": analysis,
                        "history": self.task_history,
                        "mission": runtime,
                        "context": self.context.snapshot()
                    }

                if state == "blocked":

                    self.active = False

                    return {
                        "success": False,
                        "stage": "mission_blocked",
                        "message": runtime.get(
                            "last_error",
                            "Mission is blocked."
                        ),
                        "goal": goal,
                        "goal_compilation": compilation,
                        "analysis": analysis,
                        "mission": runtime,
                        "context": self.context.snapshot()
                    }

                break

            # -----------------------------------------------------
            # Execute the selected step.
            # -----------------------------------------------------

            self._observe_cycle(phase="before_action", step=step, result=None)

            result = self._execute_step(
                step
            )

            self._observe_cycle(
                phase="after_action",
                step=step,
                result=result.get("result") if isinstance(result, dict) else result,
                verification=result.get("verification") if isinstance(result, dict) else {},
            )

            step_id = step.get(
                "id"
            )

            # -----------------------------------------------------
            # Safety limit.
            # -----------------------------------------------------

            if result.get(
                "stage"
            ) == "safety_limit":

                self.mission_runtime.mark_failed(
                    step_id=step_id,
                    result=result,
                    reason=(
                        "Autonomous step limit reached."
                    )
                )

                self.active = False

                self.context.mark_failed()

                return {
                    "success": False,
                    "stage": "safety_limit",
                    "message": (
                        "The autonomous task "
                        "stopped because the "
                        "safe execution limit "
                        "was reached."
                    ),
                    "history": self.task_history,
                    "mission": (
                        self.mission_runtime.snapshot()
                    ),
                    "context": self.context.snapshot()
                }

            # -----------------------------------------------------
            # Capability route.
            # -----------------------------------------------------

            if result.get(
                "stage"
            ) == "capability_route":

                self.mission_runtime.block(
                    reason=(
                        "Capability route requires "
                        "a capability executor."
                    ),
                    capability=step.get(
                        "capability"
                    )
                )

                self.active = False

                return {
                    "success": False,
                    "stage": "capability_route",
                    "message": result.get(
                        "message"
                    ),
                    "step": step,
                    "history": self.task_history,
                    "mission": (
                        self.mission_runtime.snapshot()
                    ),
                    "context": self.context.snapshot()
                }

            # -----------------------------------------------------
            # STEP SUCCESS
            # -----------------------------------------------------

            if result.get(
                "success",
                False
            ):

                completion_accepted = self.mission_runtime.mark_completed(
                    step_id=step_id,
                    result=result.get(
                        "result"
                    ),
                    verification=result.get(
                        "verification"
                    )
                )
                if not completion_accepted:
                    return self._unverified_completion_response(
                        goal=goal,
                        step=step,
                        result=result,
                    )

                continue

            # -----------------------------------------------------
            # STEP FAILURE / VERIFICATION FAILURE
            # -----------------------------------------------------

            # M6.1: capture and validate a new state after every failed step.
            # Never schedule a retry based on the pre-action or after-action snapshot.
            recovery_observation = self._observe_cycle(
                phase="after_failure",
                step=step,
                result=result.get("result") if isinstance(result, dict) else result,
                verification=result.get("verification") if isinstance(result, dict) else {},
            )
            recovery_summary = self._recovery_observation_summary(recovery_observation)
            retry_available, failure_policy = self._record_step_failure(
                step,
                result,
                retry_observation_fresh=recovery_summary.get("retry_ready") is True,
            )

            if failure_policy.get("stop_mission"):
                return self._failure_policy_response(
                    goal=goal,
                    step=step,
                    result=result,
                    policy=failure_policy,
                    recovery_observation=recovery_summary,
                )

            # -----------------------------------------------------
            # Bounded retry
            # -----------------------------------------------------

            if retry_available:

                continue

            # -----------------------------------------------------
            # Retries exhausted.
            # -----------------------------------------------------

            if self.mission_runtime.needs_replan():

                break

        # =========================================================
        # RE-PLANNING
        # =========================================================

        if self.mission_runtime.needs_replan():

            if self.step_count >= self.max_steps:

                self.active = False

                self.context.mark_failed()

                return {
                    "success": False,
                    "stage": "safety_limit",
                    "message": (
                        "Autonomous re-planning "
                        "limit reached."
                    ),
                    "history": self.task_history,
                    "mission": (
                        self.mission_runtime.snapshot()
                    ),
                    "context": self.context.snapshot()
                }

            try:

                # Phase 5.6: capture a fresh observation before semantic
                # re-reasoning. The new plan must be grounded in the state
                # that exists after the failed/retried execution, not the
                # stale state from the original plan.
                replan_observation = self._observe_cycle(
                    phase="before_replan",
                    result=self.context.last_result,
                )
                refreshed_state = (
                    replan_observation.get("world_state")
                    if isinstance(replan_observation, dict)
                    else None
                )
                if not self._is_fresh_world_observation(
                    refreshed_state,
                    require_live_ui=True,
                ):
                    raise RuntimeError(
                        "A fresh world-state/UI observation is unavailable or stale; "
                        "re-planning stopped safely."
                    )

                re_reasoning = (
                    self.reasoning_engine.reason(
                        self.current_goal,
                        intent,
                        context=self._context_with_approved_memory_hints(refreshed_state),
                        previous_result=(
                            self.context.last_result
                        )
                    )
                )

                # Keep the semantic re-plan itself observable without
                # mixing it into task_history (which remains execution-only).
                self._observe_cycle(
                    phase="after_replan",
                    result=re_reasoning,
                )

            except Exception as error:

                self.active = False

                self.context.mark_failed()

                return {
                    "success": False,
                    "stage": "replanning_error",
                    "error": str(error),
                    "history": self.task_history,
                    "mission": (
                        self.mission_runtime.snapshot()
                    ),
                    "context": self.context.snapshot()
                }

            if not isinstance(
                re_reasoning,
                dict
            ):

                self.active = False

                self.context.mark_failed()

                return {
                    "success": False,
                    "stage": "invalid_replanning_result",
                    "message": (
                        "Re-planning returned "
                        "an invalid result."
                    ),
                    "history": self.task_history,
                    "mission": (
                        self.mission_runtime.snapshot()
                    ),
                    "context": self.context.snapshot()
                }

            new_analysis = re_reasoning.get(
                "analysis",
                {}
            )

            new_route = re_reasoning.get(
                "route",
                {}
            )

            new_reasoning_plan = re_reasoning.get(
                "plan",
                []
            )

            if not isinstance(
                new_analysis,
                dict
            ):

                new_analysis = {}

            if not isinstance(
                new_route,
                dict
            ):

                new_route = {}

            if not isinstance(
                new_reasoning_plan,
                list
            ):

                new_reasoning_plan = []

            # -----------------------------------------------------
            # Refresh compilation
            # -----------------------------------------------------

            new_compilation = (
                new_analysis.get(
                    "compiled_goal"
                )
                if isinstance(
                    new_analysis,
                    dict
                )
                else None
            )

            if isinstance(
                new_compilation,
                dict
            ):

                compilation = (
                    new_compilation
                )

                self.current_compilation = (
                    compilation
                )

            # -----------------------------------------------------
            # Fallback plan
            # -----------------------------------------------------

            if not new_reasoning_plan:

                new_reasoning_plan = (
                    self._create_fallback_plan(
                        goal=self.current_goal,
                        analysis=new_analysis,
                        route=new_route,
                        compilation=compilation
                    )
                )

            # -----------------------------------------------------
            # Validate route
            # -----------------------------------------------------

            new_route_name = str(new_route.get("route") or "").strip().lower()
            new_has_actions = any(
                isinstance(item, dict) and item.get("type") == "action"
                for item in new_reasoning_plan
            )
            if new_route_name not in ("existing_tools", "mission", "capability") or (
                new_route_name == "capability" and not new_has_actions
            ):

                self.active = False

                return {
                    "success": False,
                    "stage": "replanning_route_changed",
                    "message": (
                        "The task now requires "
                        "a different capability "
                        "or execution route."
                    ),
                    "route": new_route,
                    "analysis": new_analysis,
                    "history": self.task_history,
                    "mission": (
                        self.mission_runtime.snapshot()
                    ),
                    "context": self.context.snapshot()
                }

            if not new_reasoning_plan:

                self.active = False

                self.context.mark_failed()

                return {
                    "success": False,
                    "stage": "empty_replanned_plan",
                    "message": (
                        "I could not create a "
                        "new executable mission plan."
                    ),
                    "analysis": new_analysis,
                    "history": self.task_history,
                    "context": self.context.snapshot()
                }

            # -----------------------------------------------------
            # Apply new mission plan
            # -----------------------------------------------------

            if not self.mission_runtime.apply_replan(
                new_reasoning_plan
            ):

                self.active = False

                self.context.mark_failed()

                return {
                    "success": False,
                    "stage": "replan_apply_failed",
                    "message": (
                        "The new mission plan "
                        "could not be applied."
                    ),
                    "history": self.task_history,
                    "mission": (
                        self.mission_runtime.snapshot()
                    ),
                    "context": self.context.snapshot()
                }

            # -----------------------------------------------------
            # Continue replanned mission
            # -----------------------------------------------------

            return self._continue_replanned_mission(
                goal=self.current_goal,
                intent=intent,
                analysis=new_analysis,
                compilation=compilation,
                route=new_route
            )

        # =========================================================
        # MISSION STOPPED WITHOUT A REPLAN
        # =========================================================

        self.active = False

        self.context.mark_failed()

        return {
            "success": False,
            "stage": "mission_stopped",
            "message": (
                "The mission could not be completed."
            ),
            "goal": goal,
            "goal_compilation": compilation,
            "analysis": analysis,
            "history": self.task_history,
            "mission": (
                self.mission_runtime.snapshot()
            ),
            "context": self.context.snapshot()
        }

    # =============================================================
    # CONTINUE REPLANNED MISSION
    # =============================================================

    def _continue_replanned_mission(
        self,
        goal: str,
        intent: Optional[Dict[str, Any]],
        analysis: Dict[str, Any],
        compilation: Dict[str, Any],
        route: Dict[str, Any]
    ) -> Dict[str, Any]:

        """
        Continue executing an already-started Runtime mission.

        This method deliberately does not call MissionRuntime.start()
        again, because start() would reset the live mission state.
        """

        while (
            self.step_count
            < self.max_steps
        ):

            if self.mission_runtime.needs_replan():

                break

            step = (
                self.mission_runtime.get_next_step()
            )

            if step is None:

                runtime = (
                    self.mission_runtime.snapshot()
                )

                if runtime.get(
                    "mission_state"
                ) == "completed":

                    self.active = False
                    self.context.mark_completed()

                    last_result = None

                    if self.task_history:

                        last_result = (
                            self.task_history[-1]
                            .get(
                                "result"
                            )
                        )

                    return {
                        "success": True,
                        "stage": "completed",
                        "result": last_result,
                        "goal": goal,
                        "goal_compilation": compilation,
                        "analysis": analysis,
                        "history": self.task_history,
                        "mission": runtime,
                        "context": self.context.snapshot()
                    }

                break

            self._observe_cycle(
                phase="before_action",
                step=step,
                result=None,
            )

            result = self._execute_step(
                step
            )

            self._observe_cycle(
                phase="after_action",
                step=step,
                result=result.get("result") if isinstance(result, dict) else result,
                verification=result.get("verification") if isinstance(result, dict) else {},
            )

            step_id = step.get(
                "id"
            )

            if result.get(
                "stage"
            ) == "safety_limit":

                self.active = False
                self.context.mark_failed()

                return {
                    "success": False,
                    "stage": "safety_limit",
                    "message": (
                        "The autonomous task "
                        "reached the safe step limit."
                    ),
                    "history": self.task_history,
                    "mission": (
                        self.mission_runtime.snapshot()
                    ),
                    "context": self.context.snapshot()
                }

            if result.get(
                "stage"
            ) == "capability_route":

                self.active = False

                self.mission_runtime.block(
                    reason=result.get(
                        "message",
                        "Capability route required."
                    ),
                    capability=step.get(
                        "capability"
                    )
                )

                return {
                    "success": False,
                    "stage": "capability_route",
                    "message": result.get(
                        "message"
                    ),
                    "mission": (
                        self.mission_runtime.snapshot()
                    ),
                    "context": self.context.snapshot()
                }

            if result.get(
                "success",
                False
            ):

                completion_accepted = self.mission_runtime.mark_completed(
                    step_id=step_id,
                    result=result.get(
                        "result"
                    ),
                    verification=result.get(
                        "verification"
                    )
                )
                if not completion_accepted:
                    return self._unverified_completion_response(
                        goal=goal,
                        step=step,
                        result=result,
                    )

                continue

            # =====================================================
            # FIX:
            # Close both:
            #
            #     mark_failed(...)
            #
            # and:
            #
            #     retry_available = (...)
            # =====================================================

            # M6.3: continuation uses the same fresh-observation and replay-lock
            # policy as the initial mission loop.
            recovery_observation = self._observe_cycle(
                phase="after_failure",
                step=step,
                result=result.get("result") if isinstance(result, dict) else result,
                verification=result.get("verification") if isinstance(result, dict) else {},
            )
            recovery_summary = self._recovery_observation_summary(recovery_observation)
            retry_available, failure_policy = self._record_step_failure(
                step,
                result,
                retry_observation_fresh=recovery_summary.get("retry_ready") is True,
            )
            if failure_policy.get("stop_mission"):
                return self._failure_policy_response(
                    goal=goal,
                    step=step,
                    result=result,
                    policy=failure_policy,
                    recovery_observation=recovery_summary,
                )
            if retry_available:
                continue
            break

        runtime = (
            self.mission_runtime.snapshot()
        )

        if runtime.get(
            "mission_state"
        ) == "completed":

            self.active = False
            self.context.mark_completed()

            last_result = None

            if self.task_history:

                last_result = (
                    self.task_history[-1]
                    .get(
                        "result"
                    )
                )

            return {
                "success": True,
                "stage": "completed",
                "result": last_result,
                "goal": goal,
                "goal_compilation": compilation,
                "analysis": analysis,
                "history": self.task_history,
                "mission": runtime,
                "context": self.context.snapshot()
            }

        self.active = False
        self.context.mark_failed()

        return {
            "success": False,
            "stage": "replanned_mission_stopped",
            "message": (
                "The replanned mission could not "
                "be completed within the safe limit."
            ),
            "goal": goal,
            "goal_compilation": compilation,
            "analysis": analysis,
            "route": route,
            "history": self.task_history,
            "mission": runtime,
            "context": self.context.snapshot()
        }

    # =============================================================
    # RUN
    # =============================================================

    def run(
        self,
        goal: str,
        intent: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:

        goal = str(
            goal or ""
        ).strip()

        replay_lock = self.mission_runtime.snapshot().get("replay_lock")
        if isinstance(replay_lock, dict) and replay_lock.get("active") is True:
            return {
                "success": False,
                "status": "needs_confirmation",
                "stage": "recovery_confirmation_required",
                "message": (
                    "A previous action may already have taken effect. "
                    "Reply 'already happened', 'did not happen; retry', or 'cancel recovery'."
                ),
                "requires_user_input": True,
            }

        if isinstance(self.pending_action_confirmation, dict):
            pending = self.pending_action_confirmation
            choice = self._pre_dispatch_confirmation_choice(goal)
            if choice == "confirm":
                self.pending_action_confirmation = None
                self.current_goal = str(pending.get("goal") or "")
                self.step_count = 0
                self.active = True
                return self._run_mission(
                    goal=self.current_goal,
                    plan=pending["plan"],
                    intent=pending.get("intent"),
                    analysis=pending.get("analysis"),
                    compilation=pending.get("compilation"),
                    route=pending.get("route"),
                    pre_dispatch_confirmed=True,
                )
            if choice == "cancel":
                self.pending_action_confirmation = None
                self.active = False
                return {
                    "success": True,
                    "status": "cancelled",
                    "stage": "action_confirmation_cancelled",
                    "message": "Cancelled. No action was executed.",
                    "goal": str(pending.get("goal") or ""),
                    "requires_user_input": False,
                }
            return self._action_confirmation_response(pending)

        if not goal:

            return {
                "success": False,
                "stage": "empty_goal",
                "message": (
                    "Please tell me what you want me to do."
                )
            }

        # =========================================================
        # PERSISTENT SESSION
        # =========================================================

        self.current_goal = goal

        self.step_count = 0

        self.active = True

        try:

            self.context.start_task(
                goal,
                preserve_context=True
            )

        except Exception as error:

            self.active = False

            return {
                "success": False,
                "stage": "session_error",
                "message": (
                    "Session memory could not "
                    "start the task."
                ),
                "error": str(error)
            }

        # =========================================================
        # GOAL COMPILER
        # =========================================================

        compilation = self._compile_goal(
            goal=goal,
            intent=intent
        )

        # =========================================================
        # COMPILED INTENT
        # =========================================================

        compiled_intent = (
            self._get_compiled_intent(
                compilation
            )
        )

        effective_intent = (
            intent
            if isinstance(
                intent,
                dict
            )
            else compiled_intent
        )

        # Do not pre-populate app/file context from a proposed intent.
        # _execute_step updates it only after observed verification succeeds.

        # =========================================================
        # SIMPLE FAST LANE
        # =========================================================

        if isinstance(
            effective_intent,
            dict
        ):

            fast_intent = str(
                effective_intent.get(
                    "intent",
                    ""
                )
            ).strip().lower()

            fast_targets = (
                "open",
                "open_file",
                "search_file",
                "search_and_open_file",
                "close_app"
            )

            target_value = str(
                effective_intent.get(
                    "target"
                ) or ""
            ).strip()

            compiler_confirmed = bool(
                compiled_intent
            )

            explicit_intent = isinstance(
                intent,
                dict
            )

            suggested_intents = compilation.get(
                "suggested_intents",
                []
            )

            single_compiled_action = (
                isinstance(
                    suggested_intents,
                    list
                )
                and
                len(suggested_intents) == 1
            )

            if (
                fast_intent in fast_targets
                and
                target_value
                and
                (
                    compiler_confirmed
                    or
                    explicit_intent
                )
                and
                (
                    explicit_intent
                    or
                    single_compiled_action
                )
            ):

                try:

                    self.brain.think(
                        effective_intent
                    )

                except Exception as error:

                    self.task_history.append(
                        {
                            "stage": "brain",
                            "error": str(error)
                        }
                    )

                fast_plan = [
                    {
                        "step": 1,
                        "id": "action_1",
                        "type": (
                            "execute_existing_intent"
                        ),
                        "goal": goal,
                        "intent": effective_intent,
                        "depends_on": [],
                        "status": "pending"
                    }
                ]

                result = self._run_mission(
                    goal=goal,
                    plan=fast_plan,
                    intent=effective_intent,
                    analysis={
                        "type": "known_action",
                        "goal": goal
                    },
                    compilation=compilation,
                    route={
                        "route": "existing_tools",
                        "reason": (
                            "Single known action."
                        )
                    }
                )

                return result

        # =========================================================
        # BRAIN
        # =========================================================

        if isinstance(
            effective_intent,
            dict
        ):

            try:

                self.brain.think(
                    effective_intent
                )

            except Exception as error:

                self.task_history.append(
                    {
                        "stage": "brain",
                        "error": str(error)
                    }
                )

        # =========================================================
        # INITIAL REASONING
        # =========================================================

        try:

            state_snapshot = (
                self.world_state.snapshot(
                    self.context.snapshot(),
                    mission_state=self.mission_runtime.snapshot(),
                    include_ui=True,
                    include_clipboard=False,
                )
            )

            state_snapshot = self._context_with_approved_memory_hints(state_snapshot)

            reasoning = (
                self.reasoning_engine.reason(
                    goal,
                    effective_intent,
                    context=state_snapshot,
                    previous_result=(
                        self.context.last_result
                    )
                )
            )

        except Exception as error:

            self.active = False
            self.context.mark_failed()

            return {
                "success": False,
                "stage": "reasoning_error",
                "error": str(error),
                "goal": goal,
                "goal_compilation": compilation,
                "context": self.context.snapshot()
            }

        # =========================================================
        # REASONING DATA
        # =========================================================

        if not isinstance(
            reasoning,
            dict
        ):

            self.active = False
            self.context.mark_failed()

            return {
                "success": False,
                "stage": "invalid_reasoning_result",
                "message": (
                    "ReasoningEngine returned "
                    "an invalid result."
                ),
                "goal": goal,
                "goal_compilation": compilation
            }

        analysis = reasoning.get(
            "analysis",
            {}
        )

        route = reasoning.get(
            "route",
            {}
        )

        plan = reasoning.get(
            "plan",
            []
        )

        if not isinstance(
            analysis,
            dict
        ):

            analysis = {}

        if not isinstance(
            route,
            dict
        ):

            route = {}

        if not isinstance(
            plan,
            list
        ):

            plan = []

        # =========================================================
        # KEEP COMPILED GOAL
        # =========================================================

        reasoning_compilation = (
            analysis.get(
                "compiled_goal"
            )
            if isinstance(
                analysis,
                dict
            )
            else None
        )

        if isinstance(
            reasoning_compilation,
            dict
        ):

            compilation = (
                reasoning_compilation
            )

            self.current_compilation = (
                compilation
            )

        # =========================================================
        # FALLBACK PLAN
        # =========================================================

        if not plan:

            fallback_plan = (
                self._create_fallback_plan(
                    goal=goal,
                    analysis=analysis,
                    route=route,
                    compilation=compilation
                )
            )

            if fallback_plan:

                plan = fallback_plan

        # =========================================================
        # EXECUTABLE / MISSION ROUTES
        # =========================================================

        route_name = str(route.get("route") or "").strip().lower()
        executable_capability_plan = (
            route_name == "capability"
            and bool(plan)
            and any(
                isinstance(step, dict) and step.get("type") == "action"
                for step in plan
            )
        )

        if route_name in (
            "existing_tools",
            "mission"
        ) or executable_capability_plan:

            if not plan:

                self.active = False
                self.context.mark_failed()

                return {
                    "success": False,
                    "stage": "empty_plan",
                    "message": (
                        "I understood the goal, "
                        "but there is no execution "
                        "step available yet."
                    ),
                    "analysis": analysis,
                    "goal_compilation": compilation,
                    "context": self.context.snapshot()
                }

            return self._run_mission(
                goal=goal,
                plan=plan,
                intent=effective_intent,
                analysis=analysis,
                compilation=compilation,
                route=route
            )

        # =========================================================
        # CONVERSATION ROUTE
        # =========================================================

        if route.get(
            "route"
        ) == "conversation":

            self.active = False

            return {
                "success": True,
                "stage": "conversation",
                "message": analysis.get(
                    "response",
                    analysis.get(
                        "reason",
                        "The task requires conversation."
                    )
                ),
                "goal": self.current_goal,
                "goal_compilation": compilation,
                "analysis": analysis,
                "context": self.context.snapshot()
            }

        # =========================================================
        # CAPABILITY FOUND
        # =========================================================

        if route_name == "capability":

            capability = route.get(
                "capability"
            )

            self.active = False

            self.mission_runtime.block(
                reason=(
                    "Required capability is available "
                    "but its executor is not implemented "
                    "in AutonomousAgent yet."
                ),
                capability=capability
            )

            return {
                "success": False,
                "stage": "capability_not_implemented",
                "message": (
                    "The required capability was "
                    "identified but its executor is "
                    "not implemented yet."
                ),
                "capability": capability,
                "goal": self.current_goal,
                "goal_compilation": compilation,
                "plan": plan,
                "mission": (
                    self.mission_runtime.snapshot()
                ),
                "context": self.context.snapshot()
            }

        # =========================================================
        # MISSING CAPABILITY
        # =========================================================

        if route.get(
            "route"
        ) == "missing_capability":

            try:

                skill_result = (
                    self.skill_builder.build(
                        self.current_goal
                    )
                )

            except Exception as error:

                self.active = False

                self.context.mark_failed()

                return {
                    "success": False,
                    "stage": "skill_builder_error",
                    "message": (
                        "I understood the goal, "
                        "but I could not prepare "
                        "the capability plan."
                    ),
                    "error": str(error),
                    "goal": self.current_goal,
                    "goal_compilation": compilation,
                    "plan": plan,
                    "context": self.context.snapshot()
                }

            self.active = False

            if isinstance(
                skill_result,
                dict
            ):

                # A capability/skill plan is preparation only. It must
                # never be reported as successful task execution.
                return {
                    "success": False,
                    "stage": skill_result.get(
                        "stage",
                        "skill_planned"
                    ),
                    "message": skill_result.get(
                        "message",
                        "I analyzed the goal and "
                        "created a capability plan."
                    ),
                    "goal": self.current_goal,
                    "goal_compilation": compilation,
                    "plan": plan,
                    "skill": skill_result.get(
                        "skill"
                    ),
                    "next_stage": skill_result.get(
                        "next_stage"
                    ),
                    "context": self.context.snapshot()
                }

            return {
                "success": False,
                "stage": "skill_builder_error",
                "message": str(
                    skill_result
                ),
                "goal": self.current_goal,
                "goal_compilation": compilation,
                "plan": plan,
                "context": self.context.snapshot()
            }

        # =========================================================
        # STOP
        # =========================================================

        self.active = False

        return {
            "success": False,
            "stage": "stopped",
            "message": route.get(
                "reason",
                "Task stopped."
            ),
            "goal": self.current_goal,
            "goal_compilation": compilation,
            "analysis": analysis,
            "context": self.context.snapshot()
        }

    # =============================================================
    # GET SESSION CONTEXT
    # =============================================================

    def get_context(
        self
    ):

        return self.context.snapshot()

    # =============================================================
    # GET CURRENT GOAL COMPILATION
    # =============================================================

    def get_goal_compilation(
        self
    ):

        return dict(
            self.current_compilation
        )

    # =============================================================
    # GET MISSION STATE
    # =============================================================

    def get_mission_state(
        self
    ):

        return self.mission_runtime.snapshot()

    # =============================================================
    # RESET CURRENT TASK
    # =============================================================

    def reset_task(
        self
    ):

        self.context.clear_task()

        self.current_goal = ""

        self.current_compilation = {}

        self.task_history = []

        self.step_count = 0

        self.active = False

        self.mission_runtime.reset()

        try:

            self.reasoning_engine.reset()

        except Exception:

            pass

        try:

            self.mission_planner.reset()

        except Exception:

            pass

    # =============================================================
    # RESET COMPLETE SESSION
    # =============================================================

    def reset(
        self
    ):

        self.context.reset()

        self.current_goal = ""

        self.current_compilation = {}

        self.task_history = []

        self.step_count = 0

        self.active = False

        self.mission_runtime.reset()

        try:

            self.reasoning_engine.reset()

        except Exception:

            pass

        try:

            self.mission_planner.reset()

        except Exception:

            pass
