# Independent referee report

**Advisory verdict: Minor revision.** The central finite testing result is sound under its stated coverage rule. The synthetic experiments provide useful counterexamples to weaker audits, and the reported counts agree with the supplied code by inspection. The main revisions concern the interpretation of the bound, a discrepancy in the written contract, and the distinction between observing wording and observing destination. A substantially stronger claim about optimal testing, human agency or practical savings would require additional evidence.

## Proposition 3 and its scope

Section 6.3 fixes the bodies, separators, successful outcomes and replies by turn. Under these conditions, the transcript uniquely determines a ternary sequence of attributed closings, and the backend record uniquely determines a ternary sequence of delivered closings. Distinct, nonempty alternatives and exact preservation of the relevant strings matter here. The fixed follow-up adds no further class.

**Necessity.** Each joint anchor represents one transcript class. Requiring direct coverage of all such classes immediately gives \(3^n\) anchors. This is a consequence of the coverage rule. A useful additional justification would explain why equality comparisons alone cannot establish correctness for an unanchored class. Replacing every observed record in that class by the same incorrect record preserves all within-class equalities.

**Attainment and uniqueness.** The paths without local closings cover both class sets bijectively. Any cover of cardinality \(3^n\) must likewise cover each class exactly once in each view. For \(n\geq1\), each list therefore contains \(2n3^{n-1}\) nonblank positions. On each path, the difference between attributed and delivered counts equals the number of local choices. These nonnegative differences sum to zero, excluding every local choice. The resulting set is unique. This argument establishes uniqueness even before the particular comparison chains are chosen.

**Sufficiency.** Each parent transformation removes one local choice, preserves the intended record for its respective view, and terminates at an anchor. Transitivity transfers the independent check to the original immutable observation. No counterexample emerges under these premises. If replies instead echo the received text, a correct local and literal pair can have different assistant replies. The full-transcript comparison then rejects a correct implementation. Section 6.3 appropriately acknowledges this limitation.

The coverage rule deserves emphasis. With separate direct checks permitted, even one variable turn allows omission to be checked jointly, both local paths for transcript alone and both literal paths for backend alone. Only one path receives both direct checks. More practically, a streaming reference can construct each expected transition from the fixture without storing complete anchor conversations.

For four turns the construction replaces 544 direct joint references with 1,088 single-view comparisons. It still requires 625 executions and \(2(81+544)=1,250\) record comparisons when joint checks are counted by view. Moreover, `check_delivery.py` constructs all 625 expected records and performs the exhaustive cross-check. The theorem saves independently supplied joint references under a particular accounting convention. The implementation establishes no runtime or storage advantage.

## Experimental audit

**Table 6.** There are \(625-81=544\) paths containing local choices and equally many containing literal choices. Keeping everything local fails 80 nonblank anchors and 544 paths while preserving both comparison relations. Sending everything or hiding local closings breaks all 544 links in the corresponding view. The switch fault has three possible adjacent positions, four language combinations and 25 remaining assignments. Only the first and third positions can coexist, giving \(300-16=284\) wrong paths. The first local choice immediately follows a literal on \(4(25+15+9)=196\) paths. This explains the smaller link count. The injected condition uses the preceding **declared** literal choice in `observe`, an important detail for consecutive local turns.

**Table 7.** Each constant substitution preserves one original path. Cycling preserves the complete unpaired multiset by permutation while preserving no individual display. Reusing displayed history escapes only on the blank path. Scripted answers without calls preserve all displays and no backend records. With distinct replies, stale storage can escape through request four when only positions one and four are unrestricted, giving nine paths. Request five leaves three. Constant answers mask the fault entirely. `probe_final_commit.py` correctly isolates the remaining endpoint problem. All 81 displays and request sequences survive corruption of the fifth committed reply, while no history survives. The archived JSON agrees with these derivations.

**Table 8.** The four internal and external pass pairs are respectively \((81,81),(81,0),(0,0),(81,0)\). The references construct expected prefixes independently of `Chat`, although they share fixture definitions with the driver. The observation probe exercises only local choices and omissions.

A decisive additional control would exchange local and literal destinations before recording, retaining the selected wording and freezing the original declaration in an independent outer driver. Internal checks against the altered declaration and external wording checks should pass all 625 paths. Original-declaration backend checks should reject 624. Any other result warrants investigation. This is an untested observation boundary, not evidence of a defect in `Chat`.

## Originality and prioritized revisions

The closest precedent described in Section 2 is Gemini CLI issue #10094, which already proposes local acknowledgment and exclusion from subsequent model inputs. The manuscript also identifies local processing in `@ty` and courtesy removal in Promptsciously. The paired comparisons resemble standard noninterference and metamorphic testing. The strongest contribution is their application to independently selectable destinations, with a precise joint-cover result and concrete faults that defeat plausible audits. Priority beyond the supplied descriptions remains unverified.

Removing “necessary irrationality” leaves a coherent specification. Voluntary authorship motivates preserving the declaration. Equal model input is an additional engineering constraint. Neither follows from the other, and the illustrated utility function makes thanking rational under the speaker’s preferences.

1. **Required.** Qualify `spec/contract.md` R2 as “A marked, recognized standalone acknowledgment after completion is local.” `courtesy.py` forwards unsupported examples such as “Thanks again.” This is a contract discrepancy, not an observed routing defect.
2. **Required.** Describe Proposition 3 as minimizing “jointly referenced paths under direct coverage of both intended record sets.” State the comparison and execution costs alongside the bound.
3. **Recommended.** Add the destination-only corruption control and clarify whether Quint symbol 7 represents a marked decoration around literal data. Its canonical body coincides with ordinary thanks, so it cannot independently establish verbatim transmission of a distinct decorated literal.

This assessment used static inspection and independent derivation. It did not execute Python or Quint, reproduce inference or retry experiments, inspect a real interface, or independently verify the cited literature.
