# Paired investigation evaluation

Use the same five fictional hotel packets for two observed runs. The packets omit observation codes and expected results. They are short excerpts for a controlled exercise, separate from the answer-bearing [engine fixtures](../examples/investigations/). They do not contain real account information.

From the project root, generate the inputs locally.

```sh
python3 evaluation/compare.py packets > /tmp/uw-packets.json
python3 evaluation/compare.py sheet > /tmp/uw-baseline.json
python3 evaluation/compare.py sheet > /tmp/uw-candidate.json
```

Give only the packets to the tested workflow. Use a fresh run per packet to avoid mixing the alternative versions of the hotel. Hold configuration, model, budget and access constant except for the change under test. Keep the reviewer blind to the variant where possible. Record what each run actually exposed to the underwriter, including which skills it opened. If a run exposes no answer for a topic, leave that topic absent. A finished investigation step alone earns no credit.

Independently complete the two sheets. Leave each packet hash unchanged. The reviewer must enter a count of unsupported findings on every packet, including a deliberate zero when there are none. Count a material assertion that its cited evidence cannot support, such as inferring ownership from an advertisement. For each observed topic use the following shape.

```json
{
  "observations": {
    "shuttle": {"state": "open_question", "documents": ["D1", "D2"]}
  },
  "unsupported_findings": 0
}
```

Topics are `placement`, `shuttle`, `roof` and `water`. States are `unobserved`, `open_question`, `discrepancy_for_review`, `documented` and `corroborated`. Only credit a document after checking the cited passage against that packet. The comparison checks IDs, states and the expected supporting set. The human reviewer evaluates interpretation, relevance and the actual wording.

```sh
python3 evaluation/compare.py compare /tmp/uw-baseline.json /tmp/uw-candidate.json
```

The report shows both results by packet, missed topics and changes in supported topics and unsupported findings separately. More supported topics and fewer unsupported findings are desirable. The nine topic expectations are a pilot rubric, not a statistical estimate. Review reversals individually. The repository tests exercise the comparator with synthetic values. No paired live-agent results have been collected.
