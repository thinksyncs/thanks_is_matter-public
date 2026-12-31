# Agent contract and scope

This file describes two interfaces. The ordinary [task assistant](../natural.py) observes one raw message and service state. The [diagnostic terminal](../choice_cli.py) can vary declarations independently of text. R6–R12 concern explicit declarations, and R13–R16 specify ordinary input. Both commit the original words, observe actual attempts and keep model history separate. R2's explicit acknowledgment label is specific to the declared interface. The ordinary service uses the separate whole-message rule in R15.

## Declared interface

The agent is a serial dialogue mediator.
The environment designates a completion flag and an authored message type. An
independent reference stream consists of the intended task bodies, including
content that happens to look like thanks. Both lanes receive the same model
answers on matching calls. A "task" below includes decisions and literal data.
This contract is a research target. It does not authorize any external action.

| ID | Required observable | Boundary or negative control |
| --- | --- | --- |
| R1 | Retain the exact authored input in the successful display turn, even for a local acknowledgment. | Lose a decoration or hide a local acknowledgment. |
| R2 | Only a marked standalone acknowledgment that matches a recognized form after completion is local. It emits no model request, changes no model history and grants no permission. | Insert the thank-you into model history or record it as a decision. |
| R3 | Every other accepted turn produces exactly one backend request. Content, explicit assent, refusal and correction retain their reference meaning. An incomplete turn, unmarked data or a mixed message must never be consumed as an acknowledgment. | Drop a thank-you supplied as data or treat a pending acknowledgment as approval. |
| R4 | For correctly marked, supported decorations, every canonical request, including its preceding model history, equals the undecorated reference request. | Copy a display-only event into the next request. |
| R5 | A backend error before a response must leave both committed histories unchanged. A retry is a new attempt. | Commit a failed turn or corrupt a retry. |
| R6 | For an identical nonblank task body, selecting or clearing the authored opening `please ` in `send_task` must preserve the exact request on every turn, including later turns. The displayed user text is the opening concatenated with the unchanged body. | Change case, trim spaces, omit an internal `please`, add metadata to the prompt, or compensate for an input increase with a shorter answer. |
| R7 | For a nonblank body x and explicitly local text p, s, display p + x + s and send x unchanged once. A separate recognized acknowledgment after completion changes only the display, even with a later follow-up. | Silently classify an instruction as local, drop a quoted word, or let the visible transcript enter a subsequent request. |
| R8 | At every prefix, compare calls at the backend boundary and committed model history with the independent task reference. On success, compare both displayed messages with the selected wording and actual reply. | Copy the first answer into a later history slot, fabricate a reply without making the required call, or change the declared closing before delivery. |
| R9 | Before sending, support omission, local display and literal transmission. Keep the default literal for unmarked text. Allow a blank field without requiring deletion. Let the speaker inspect and change the exact outgoing text and destination. | A compulsory default, silent delivery change or stale preview. Check the actual client and its rendered output separately. |
| R10 | Preserve each declaration across changes of destination. With fixed replies, a local choice must match literal transmission in attributed words and omission in all backend requests and committed histories. All other declarations stay fixed. | A local closing reaches the model only when the preceding closing was sent literally. |
| R11 | With the confirmation interface, only the current preview for this chat may be submitted. It holds one exact request, including history. Cancel, replacement, submission and a later send invalidate it. | Try a stale or copied plan or try to reuse a plan after a timeout. |
| R12 | After successful confirmation, record the turn number, closing and destination in a local receipt. Compare the route with an independent record of the original choice. | Flip the route before preview. The preview, receipt and request can agree with each other while violating the original choice. |

[Section 6.1–6.4](../paper/alphaxiv.tex#L827-L1236) distinguishes the value of protecting authorship from the input budget. The [terminal client](../choice_cli.py) exercises R9. The Python adapter alone cannot certify that the speaker understood the choice. The [observation test](../paper/reviews/probe_observation.py) uses simulated output and tests the boundary of that guarantee. R10 is checked on all [625 successful paths](../check_delivery.py) with indexed replies. This is a concrete Python check. It does not extend the existing Quint state space. The inspection effort and willingness to use the feature have not been measured.

R11 and R12 apply to `Chat.preview`, `cancel` and `confirm`. The session has one outstanding preview. Text includes its separator and a blank closing is shown as omitted. New nonempty closings default to literal transmission. Editing a nonempty closing within that turn preserves its last route by default. The terminal client uses an explicit send action and scripted responses. The [terminal tests](../test_choice_cli.py) freeze intended choices before input. The [confirmation tests](../test_confirmation.py) exercise failure and cancellation. The `transcript` and `receipts` properties return tuples. The older `display` property returns a list copy. Receipts retain the closing locally and should be subject to the transcript's retention policy. The legacy send methods remain available for direct use without a preview.

R8 makes the paired check in [Section 6](../paper/alphaxiv.tex) explicit. Use the selection recorded before the component under test. Collect requests at an independent backend recorder. Equal displays can come from different field boundaries, so do not infer a declaration from the rendered string. The reference is determined by intended bodies and permitted local acknowledgments. An empty request sequence is correct only when the reference requires no calls. Check the [indexed-reply experiment](../check_history.py) separately from the bounded Quint model, which abstracts displayed replies.

R7 extends the field interface to arbitrary lengths and languages. The caller marks both local fields and must expose the body and destination to the speaker. Never use a text heuristic to fill these fields. If unsure, send the whole message literally. A standalone message uses the narrower R2 test. An unsupported acknowledgment such as “Thanks again.” is forwarded literally. A single string with a newline, carriage return or backtick bypasses the templates. Explicit fields preserve these characters exactly. The existing abstract Quint symbols for a decorated task and a local acknowledgment still apply. Concrete matching, spelling, token counts and task accuracy are outside that model.

R6 specializes R1 and R4. With fixed serialization and tokenizer, identical requests yield identical input token IDs. Identical generated IDs require reproducible inference. The acceptance test compares both arrays per call, including an emitted end token. The requirement does not constrain a literal request that forwards the opening to the model. A marked opening may be empty or spelled `please ` or `Please `. The isolated inference experiment tests lowercase only.

The interface caller is trusted to identify outer expressions, task completion
and the use of text as data. A declaration error is measured separately from
a transport error. The model treats successful calls atomically and collapses
request bodies to distinct symbols. Its result does not establish parser
correctness, human behavior, persistence across crashes or exactly-once
delivery of external effects. The implementation tests must observe backend
requests and both histories independently. No liveness property is assumed.

## One message per send

The user submits one ordinary message to a calculation and copy assistant. No setup, role label, destination selection or confirmation is requested. Input consists of the submitted Unicode string and the service's own completion state. The grammar is part of that service's definition. A general chat relay that promises verbatim delivery should pass the full message unchanged.

| ID | Required observable | Independent check |
| --- | --- | --- |
| R13 | A single nonblank string is enough. The application receives and displays the exact submitted message, including outer words. No extra model call infers its role. | Compare the entire transcript to the original messages and captured backend replies. |
| R14 | With exactly one decomposition under [the grammar](../natural_rules.json), send the exact internal task once. Preserve case, spaces and quoted payloads. | Compare model requests and history at every prefix with an independent plain-task run. |
| R15 | After a completed request, a listed standalone acknowledgment produces a local reply with no model call or model history change. An uncompleted or failed request grants no such permission. | Check the same string at cold start, after success and after a timeout. |
| R16 | A nonmatching message or multiple parses trigger literal delivery. No zero-increment claim applies to that path. | Include uncovered polite forms, mixed instructions and protected literal controls in the denominator. |

A successful model answer ends a task in this service. The completion bit describes application state rather than a human decision. A failure clears the bit and leaves the two committed histories unchanged. No attempt is silently repeated. These are Python and offline demo checks. The earlier Quint model does not cover inference of intent, grammar recognition or these interface rules.

The application receives the message. Whether the speaker also wants the underlying model to receive the entire string can be unobservable. See [the experiments and conditions](../NATURAL.md) for the collision test and limitations.
