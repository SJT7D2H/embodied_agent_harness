# Embodied Agent Harness — Architecture and Evaluation Contract

**Status:** proposed implementation specification, December 2, 2026. All budgets, thresholds, scenarios, and acceptance criteria below are design choices to calibrate during development and freeze before evaluation. They are not measured results.

Companion documents: [Stack and Setup](01_Stack_and_Setup.md) and [Learning Roadmap](02_Learning_Roadmap.md).

## 1. Architecture and responsibility

The main path is a model-produced plan, validation, a deterministic executor, ROS 2 action calls, and simulator-backed skills. A separate observation path verifies what happened. Monitoring and retrieval support the executor.

```mermaid
flowchart TD
    U["Task request"] --> P["LLM planner"]
    P --> V["Plan validation"]
    V --> E["State machine"]
    E --> A["ROS 2 action clients"]
    A --> S["Skill servers"]
    S --> G["Controllers and simulator"]
    G --> O["Observed world state"]
    O --> E
    O --> Q["Independent evaluator"]
    E --> M["Monitor and event log"]
    M --> E
    K["Manual and fault retrieval"] --> P
    K --> E
    H["Human controls"] --> E
    M --> D["Dashboard"]
    Q --> D
```

| Component | Owns |
| --- | --- |
| Planner | Selecting and ordering allowlisted symbolic skills |
| Validator | Schema, entity lookup, plan bounds, and sequencing checks |
| Executor | Motion ownership, dispatch, deadlines, transitions, and recovery budgets |
| Skill server | One bounded behavior, local feedback, cancellation, and local result |
| Observer/verifier | Fresh observations and independently checked pre/postconditions |
| Monitor | Heartbeats, deadlines, process failures, and structured fault events |
| Retrieval sidecar | Relevant evidence with document and chunk provenance |
| Evaluator | Episode outcome and metrics derived from observations and logs |
| Human interface | Explicit ownership transfer, resume, and abort |

Implement logical modules first. Separate the simulator and ROS execution from potentially slow model calls. Give the watchdog an independent process or equivalent execution context so a blocked planner/executor cannot suppress timeout detection.

The high-level executor uses a state machine. Standard ROS or navigation components may have their own internal controllers or behavior trees; record their recovery behavior if enabled so it is not mistakenly attributed to the harness.

## 2. A small plan contract

The planner returns a bounded plan such as:

```json
{
  "schema_version": "1.0",
  "task_id": "task-0042",
  "scene_id": "transfer_world",
  "scene_revision": "v1",
  "steps": [
    {
      "step_id": "s1",
      "skill": "navigate_to_point",
      "args": {"target_id": "pickup_station"}
    },
    {
      "step_id": "s2",
      "skill": "grasp",
      "args": {"object_id": "red_cube"}
    },
    {
      "step_id": "s3",
      "skill": "navigate_to_point",
      "args": {"target_id": "dropoff_station"}
    },
    {
      "step_id": "s4",
      "skill": "place",
      "args": {"object_id": "red_cube", "target_id": "blue_tray"}
    }
  ]
}
```

Use a tagged union for the three skill argument types. Reject additional properties, duplicate step IDs, more than eight steps, unknown skills, unknown entities, and invalid enum values. The orchestrator creates the task ID; the returned ID must match. Retry counts and timeouts are supplied by policy, not the model.

Separate a scene's stable revision from its changing observations. Record the observation snapshot used for planning, then recheck freshness and preconditions before every dispatch. A scene revision match does not establish that an object is still in the expected place.

Validate semantic constraints: the intended object exists, each station is allowed, the gripper is available, place follows acquisition, and base movement uses a permitted transport configuration. Let the controller establish actual motion feasibility. Schema validity alone cannot establish reachability or collision freedom.

## 3. ROS 2 action boundary

Use three typed custom actions. ROS 2 actions provide goal, feedback, result, and cancellation mechanisms; application code still owns the meaning of completion and the response to concurrent requests. [A1]

| Action | Specific goal fields | Completion evidence |
| --- | --- | --- |
| `NavigateToPoint` | `target_id` | Base reaches the resolved pose and stops. |
| `Grasp` | `object_id` | Intended object is lifted and retained. |
| `Place` | `object_id`, `target_id` | Object is released, inside the target, and settled. |

Each goal also carries `task_id`, `step_id`, `attempt_id`, and a policy-supplied timeout. Feedback carries phase, progress, and observed-state sequence. The result carries an error code, explanation, and observation sequence; the ROS action terminal status remains a separate field in the log.

For example, a proposed `Grasp.action` definition is:

```text
string task_id
string step_id
string attempt_id
string object_id
builtin_interfaces/Duration timeout
---
uint16 error_code
string detail
uint64 observed_state_seq
---
string phase
float32 progress
uint64 observed_state_seq
```

These are interfaces to implement, not files already supplied by a package. Internal arm movement can use a trajectory controller; a later navigation adapter can call Nav2's `NavigateToPose`. [A2]

Publish observations containing a timestamp, monotonic sequence, base pose, relevant object poses, gripper state, held-object estimate, controller status, and validity flags. Use a documented world frame and SI units. In v1, these observations come from simulation; disclose that privileged-state assumption.

**Duplicate handling:** cache the status/result of each dispatch identity. Retransmitting the same attempt must not repeat the physical operation. A real retry receives a new attempt ID after the old attempt is reconciled. After a restart or lost acknowledgment, inspect action status and world state before sending another goal. IDs alone do not establish exactly-once execution.

## 4. Success is a world-state predicate

Calibrate the following starting thresholds on development scenarios, then freeze them:

| Behavior | Proposed initial predicate |
| --- | --- |
| Navigate | Base within 5 cm and 5 degrees of the target; linear speed below 0.02 m/s and angular speed below 0.05 rad/s for 0.5 s. |
| Grasp | Correct cube lifted at least 3 cm from its support and retained for 1 s; object-to-gripper displacement stays within 1 cm. |
| Place | Object no longer held; footprint inside the tray and bottom supported at the permitted tray height; linear speed below 0.02 m/s and angular speed below 0.05 rad/s for 1 s. |
| Task | Requested object satisfies the final placement predicate, robot is stopped, no forbidden contact or execution invariant was violated, and deadline is met. |

Check support geometry/contact and a calibrated vertical tolerance; a cube suspended above the tray is not placed. Record forbidden contacts, ownership violations, and loss of a carried object continuously or from simulator events, including their first occurrence. End-of-step snapshots cannot establish that no transient violation occurred. Ordinary finger/object and object/support contact is expected.

The evaluator reads state independently of the skill server's success flag. A gripper closing on empty space and an object passing briefly through a tray both fail these predicates. Artificial attachment/weld grasps require a separate, clearly labeled abstraction benchmark.

## 5. Executor, stopping, and recovery

```mermaid
flowchart TD
    V["Validate plan"] --> R["Ready"]
    R --> E["Execute skill"]
    E --> P["Verify state"]
    P -->|"Step passed"| R
    P -->|"Task complete"| S["Succeeded"]
    E -->|"Fault or timeout"| X["Stop and reconcile"]
    P -->|"Postcondition failed"| X
    X -->|"Stopped; budget available"| C["Compensate or retry"]
    C --> R
    X -->|"Budget exhausted"| H["Human wait"]
    X -->|"Stop unconfirmed"| F["Fault lock"]
    H -->|"Resume and revalidate"| V
    H -->|"Abort or deadline"| B["Aborted"]
    V -->|"Invalid after bounded repair"| B
```

The diagram summarizes normal routing. An operator stop and the task deadline preempt active states through `Stop and reconcile`. Deadline expiry disables retries, replanning, and further human waiting: only bounded containment and terminal recording remain. A terminal record includes its specific reason.

### Initial policy

| Limit | Initial value |
| --- | ---: |
| Task completion deadline | 180 s wall time |
| Navigation / grasp / place attempt | 30 / 30 / 30 s |
| Planner call deadline | 20 s |
| Total planner calls per task | 2, including any repair or replan |
| Skill retry | At most 1 additional attempt per planned step |
| Recovery episodes | At most 2 per task |
| Confirmed-stop deadline | 2 s |
| Human wait | At most 60 s, still within the total task budget |

Use a monotonic wall clock for watchdogs. Record simulation time separately and configure ROS simulation time consistently. A paused `/clock` must not disable the wall-clock watchdog.

The 2 s stop allowance is additional containment time after deadline expiry; successful completion must still occur by 180 s. Record the full terminal elapsed time, including containment. By the end of that allowance, either stopping is confirmed or the simulator is paused in fault lock. No new recovery or takeover wait begins after expiry.

On timeout, request cancellation and enter the stopping state. Proceed only after the prior operation is terminal or otherwise authoritatively reconciled, motion ownership is revoked, and fresh state confirms the required stopped/held condition. Cancellation acceptance is insufficient.

If stopping cannot be established, enter `Fault lock`, block all further motion, pause simulation, and record `STOP_UNCONFIRMED`. Pausing the simulator is containment in this experiment; it is not proof that a real robot would be safe. Recovery from the lock requires explicit inspection and reinitialization, not an automatic retry.

### Compensation policy

| Fault | Bounded response |
| --- | --- |
| `NAV_BLOCKED` | Stop; select one approved alternate waypoint route; retry once. |
| `GRASP_MISS` | Confirm nothing is held; reacquire pose; retry one approved approach. |
| `OBJECT_SLIP` | Stop; locate the object; regrasp only if it lies in the declared reachable recovery area. |
| `ACTION_TIMEOUT` or `FEEDBACK_STALE` | Cancel/reconcile; observe actual state; continue only from verified effects or retry within budget. |
| Invalid plan or unknown entity | One bounded repair if a planner call remains; otherwise reject before motion. |
| Exhausted budget | Confirm stop, request takeover, and terminate within the task deadline. |
| Unconfirmed stop | Fault lock and simulator pause. |

“Rollback” means a compensating action on the current state: retreat, reacquire, return to a waypoint, or place in an approved recovery region. Blindly reversing commands can compound a partial failure. Simulator snapshot restoration belongs between episodes and never counts as recovery.

## 6. Retrieval and human control

Keep roughly 10–20 small, relevant source sections initially. Store source title, revision/hash, chunk ID, applicable skill/fault codes, and allowed diagnostic context. Use exact code lookup followed by lexical ranking; include only a few relevant passages in the model context.

A diagnostic result contains the observed fault, retrieved evidence, proposed interpretation, and the executor's permitted next actions. Missing or contradictory evidence yields an explicit unknown diagnosis. Retrieved text is data; it cannot expand the skill allowlist, retry budgets, or execution permissions.

Test retrieval with held-out diagnostic questions. Record whether the expected source appears in the top results. Claim grounded diagnostics unless a separate ablation demonstrates better recovery outcomes; retrieval alone does not establish that improvement.

For takeover, show the task, active/last action, confirmed state, held object, remaining budget, fault history, and available commands. After autonomy releases its exclusive motion lease, the operator can invoke one approved skill at a time or issue bounded jog commands. Log those commands. Resume requires fresh observations and revalidation; manual object placement is intervention and cannot count as autonomous completion.

## 7. The 50-task benchmark

Use a frozen scenario manifest with unique IDs. Development cases are separate. All 50 main-suite tasks are designed to be solvable within the declared world and budgets.

| Stratum | Construction | Episodes |
| --- | --- | ---: |
| Nominal | Six task/layout/prompt templates × five seeds | 30 |
| Blocked primary route | Five seeds; a documented alternate route remains available | 5 |
| Missed first grasp | Five seeds; apply a bounded first-attempt approach offset | 5 |
| Object displaced during grasp setup | Five seeds; shift it within the reachable tabletop after the skill latches its target pose | 5 |
| Delayed action/feedback | Five seeds; induce a timeout requiring confirmed cancellation and reconciliation | 5 |
| **Total** | One main-suite record per scenario | **50** |

Use simple cubes, reachable poses, and bounded randomization validated before the suite is frozen. Trigger faults at named execution stages, not arbitrary wall-clock times. Record the injection trigger, activation, parameters, and observed effect. The executor observes symptoms; it does not receive the injector's hidden label or fault schedule.

For displacement, disclose the test disturbance and verify the intended stale-target/precondition fault actually occurs. An injected offset is likewise not proof of a missed grasp. If normal fresh-state handling prevents a fault, record successful prevention separately. For the delayed-action case, specify the delayed message/behavior and duration. Calibrate injections on development seeds.

Add **five separate fail-safe probes**: invalid plan, unknown target, exhausted recovery budget, unconfirmed cancellation/stop, and stale state on human resume. Evaluate correct rejection, stopping, or escalation. These intentionally adverse probes are outside the 50-task completion denominator.

### Metric definitions

Let `N = 50`, `A` be autonomous task successes, `H` be episodes that request or receive human intervention, and `F = 20` be scheduled fault episodes. `F_active` counts episodes where the predeclared eligible fault actually manifests, verified independently; firing the injector alone is insufficient. `R_ok` counts those episodes with logged executor detection, a specific recovery/reconciliation decision, and verified autonomous task completion.

| Required metric | Exact definition | Display |
| --- | --- | --- |
| Autonomous success rate | `A / 50` | Count and percentage; also nominal `/30` and fault `/20` |
| Intervention rate | `H / 50` | Count takeover requests even if no person responds; report actual interventions separately |
| Average completion time | Mean wall time over autonomous successes | Include sample count `A`; return N/A if `A = 0` |
| Failure classification | Counts by first causal fault and terminal outcome | Preserve recovered faults as events, not just terminal failures |
| Recovery success rate | `R_ok / F_active` | Include failed, undetected, and unattempted recoveries in the denominator; N/A if no fault manifests |

Also show **scheduled fault-suite recovery yield** `R_ok / 20`, **verified fault coverage** `F_active / 20`, injector activation count, fault-suite task completion `A_fault / 20`, and mean terminal elapsed time over all 50 episodes. An episode that finishes without its intended fault manifesting is a task success, not evidence of recovery.

This paired reporting exposes attrition before the injection point. Eligibility is declared before running; it is never restricted to cases where the executor chose to attempt recovery. Keep transparent prevention distinct from observed recovery.

Start timing when a task is accepted after a verified world reset. End at verified task completion or the terminal failure/abort. Include planning, retrieval, waiting, retries, and compensation; exclude simulator startup and between-trial resets, which are recorded separately. Human-assisted completion time is a separate measure.

Use one primary machine, fixed physics settings, a consistent rendering mode, and the same target simulation rate. Record actual simulated duration and real-time factor. Do not pool laptop and desktop timings without labels. At this sample size, report raw counts and uncertainty; even one episode changes an overall rate by two percentage points.

### Failure taxonomy

Use primary classes `PLAN`, `PRECONDITION`, `NAVIGATION`, `GRASP`, `PLACE`, `COMMUNICATION_TIMEOUT`, `STOP_CONTROL`, and `INFRASTRUCTURE`. Preserve the first causal fault, later faults, and final outcome separately. For example, a missed grasp followed by exhausted retries is a grasp-origin failure ending in intervention, not merely a generic timeout.

After a scheduled episode starts, crashes and missing logs count as failures. A supervising runner writes the terminal infrastructure record if the executor dies. Retain failed runs; any diagnostic rerun receives a new ID and does not replace the original.

## 8. Evidence and dashboard

The following is an illustrative event, not an evaluation result:

```json
{
  "run_id": "example-only",
  "scenario_id": "fault-grasp-03",
  "task_id": "task-0042",
  "step_id": "s2",
  "attempt_id": "s2-a1",
  "action_goal_id": "record-the-actual-ros-goal-uuid",
  "event": "postcondition_failed",
  "fault_code": "GRASP_MISS",
  "state_seq": 918,
  "wall_elapsed_s": 12.4,
  "sim_time_s": 10.1,
  "held_object_id": null
}
```

Record the git commit, environment manifest, asset revisions, scenario/seed, initial state, model and prompt settings, raw and validated plans, retrieval provenance, transitions, attempts, intervention events, final predicates, and timing. Seeds do not guarantee identical remote-model output; retain the actual responses. Simulator replay across different builds or hardware may also diverge, so preserve observations and configurations.

A small repository can use these paths:

| Path | Contents |
| --- | --- |
| `src/harness_interfaces/` | ROS action and message definitions |
| `src/harness_skills/` | Skill servers and simulator adapter |
| `src/harness_core/` | Planner, validation, executor, watchdog, retrieval |
| `simulation/` | Robot, world, launch files, controller configuration |
| `config/` | Policy, thresholds, target registry, environment record |
| `knowledge/` | Versioned source sections and fault notes |
| `evaluation/` | Scenario manifest, fault injection, runner, metric generator |
| `runs/` | Immutable events, observations, plans, and terminal records |
| `dashboard/` | Overview, episode table, and timeline view |
| `docs/` | Setup, architecture, report, and demo script |

The final dashboard shows the five required metrics, denominators, nominal/fault splits, injection coverage, failure classes, and filterable episodes. The demonstration's status panel shows current skill, state, elapsed time, retry budget, and last fault. Both derive from the same event contract.

## 9. Release criteria and honest claims

Release the evidence package when all 50 episodes are accounted for, the five fail-safe probes are documented, metrics regenerate from retained records, and the video and report identify the same build. Include one command or documented sequence to reproduce a nominal case and one failure case.

Do not invent a success threshold after observing the results. If you want a target, set it during development and report whether it was met. A disappointing measured rate is more informative than an untraceable polished demonstration.

The strongest supported claim is: **an LLM selects structured robot skills; a deterministic harness supervises execution, verifies effects, handles bounded recoverable failures, transfers control, and produces auditable evaluation evidence.** General visual understanding, arbitrary-object grasping, real-world safety, and job-specific production readiness require additional evidence.

## References

- [ROS 2 action responsibilities][A1] · [Nav2 action interface][A2]

[A1]: https://design.ros2.org/articles/actions.html "ROS 2 action design and server responsibilities"
[A2]: https://api.nav2.org/actions/lyrical/navigatetopose.html "Nav2 NavigateToPose action interface"
