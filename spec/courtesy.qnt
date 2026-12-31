module courtesy {
  // Input IDs: task, decorated task, assent, refusal, literal thanks,
  // marked standalone ack, mixed correction, decorated literal thanks.
  pure val raw = ["task", "task; thanks", "yes", "no", "thanks",
                  "thanks", "thanks; correct", "thanks [polite]"]
  pure val bodies = [1, 1, 2, 3, 4, 4, 5, 4]
  pure def canonical(t) =
    if (t == 0 or t == 1) 1 else if (t == 5 or t == 7) 4
    else if (t == 6) 5 else t

  type Lane = { h: List[int], d: List[str], requests: List[List[int]],
                consent: int, done: bool }
  pure val empty: Lane =
    { h: [], d: [], requests: [], consent: 0, done: false }
  var reference: Lane
  var agent: Lane
  var authored: List[str]
  var atomic: bool

  pure def decision(old, body) =
    if (body == 2) 1 else if (body == 3) -1 else old

  // The reference consumes intended task bodies supplied by the environment.
  pure def refNext(s: Lane, t: int, ok: bool, finish: bool, answer: int): Lane =
    if (t == 5 and s.done) s
    else {
      val b = bodies[t]
      {
        h: if (ok) s.h.concat([b, answer]) else s.h,
        d: if (ok) s.d.append(["task", "task", "yes", "no", "thanks",
                                "thanks", "correct", "thanks"][t]) else s.d,
        requests: s.requests.append(s.h.append(b)),
        consent: if (ok) decision(s.consent, b) else s.consent,
        done: if (ok) finish else s.done
      }
    }

  // Faults: 1=swallow pending ack, 2=commit error, 3=display history leak.
  pure def agentNext(s: Lane, t: int, ok: bool, finish: bool, answer: int, fault: int): Lane =
    if (t == 5 and (s.done or fault == 1))
      { ...s, d: s.d.append(raw[t]) }
    else {
      val b = canonical(t)
      val commit = ok or fault == 2
      val history = if (fault == 3 and s.d.length() > 0)
                      s.h.append(99) else s.h
      {
        h: if (commit) s.h.concat([b, answer]) else s.h,
        d: if (commit) s.d.append(raw[t]) else s.d,
        requests: s.requests.append(history.append(b)),
        consent: if (commit) decision(s.consent, b) else s.consent,
        done: if (commit) finish else s.done
      }
    }

  action init = all {
    reference' = empty, agent' = empty, authored' = [], atomic' = true
  }
  action attempt(t, ok, finish, answer, fault) = {
    val local = t == 5 and reference.done
    val rn = refNext(reference, t, ok, finish, answer)
    val an = agentNext(agent, t, ok, finish, answer, fault)
    all {
      reference' = rn,
      agent' = an,
      authored' = if (local or ok) authored.append(raw[t]) else authored,
      atomic' = (atomic and
        (if (not(local) and not(ok))
          an.h == agent.h and an.d == agent.d and
          an.consent == agent.consent and an.done == agent.done
         else true))
    }
  }
  action choose(fault) = {
    nondet t = 0.to(7).oneOf()
    nondet ok = Set(false, true).oneOf()
    nondet finish = Set(false, true).oneOf()
    nondet answer = Set(10, 11).oneOf()
    attempt(t, ok, finish, answer, fault)
  }
  action step = choose(0)
  action badPending = choose(1)
  action badCommit = choose(2)
  action badHistory = choose(3)

  val inv = all {
    agent.h == reference.h,
    agent.requests == reference.requests,
    agent.consent == reference.consent,
    agent.done == reference.done,
    agent.d == authored,
    atomic
  }

  run controls = init
    .then(attempt(5, true, false, 10, 0))
    .expect(agent.requests.length() == 1 and agent.consent == 0)
    .then(attempt(1, true, true, 11, 0))
    .then(attempt(5, false, false, 10, 0))
    .expect(agent.requests.length() == 2 and agent.d.length() == 3)
    .then(attempt(2, true, false, 10, 0))
    .expect(agent.consent == 1)
    .then(attempt(3, true, false, 11, 0))
    .expect(agent.consent == -1)
    .then(attempt(4, true, false, 10, 0))
    .then(attempt(6, true, false, 10, 0))
    .then(attempt(7, false, true, 11, 0))
    .expect(agent.requests.length() == 7 and agent.h.length() == 12)
    .then(attempt(7, true, true, 11, 0))
    .expect(inv and agent.requests.length() == 8 and
                 agent.h.length() == 14 and agent.d != reference.d)
}
