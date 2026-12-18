# Duffel API workshop: status

Format: Socratic. Jay writes all code; Claude asks one question at a time, reviews, and does not hand over solutions.
Goal: small test-mode integration before the Duffel Solutions Engineer call.
Assumed stack: Python 3.14 + requests + python-dotenv, VS Code, .venv; token in .env as API_KEY. Call date: Monday 2026-12-21. Plan: finish Module 6 on Friday 18 Dec, Module 7 over the weekend.

## Syllabus
1. The model: offer request, offer, order (discussion) - DONE 2026-12-17
2. First search: auth, versioning, Duffel Airways (hands-on) - DONE 2026-12-17
3. Offers: choosing, expiry, price changes (hands-on) - DONE 2026-12-17
4. Booking an order: passengers, payment, failures (hands-on) - DONE 2026-12-18
5. Webhooks: receiving, verifying, duplicates (hands-on) - DONE 2026-12-18
6. Airline-initiated changes (hands-on) - DONE 2026-12-18
7. Solutions Engineer round (discussion) <- CURRENT

## Progress
### Module 1 (done 2026-12-17)
- Jay reasoned out: availability belongs to the airline; price is the airline's fare plus his own markup; an offer is a quote with a deadline (expires_at); an order is separate because it has a life after booking (cancellation, airline changes); webhooks tell his code about changes it did not start.
- Needed prompting on: a saved result cannot contain later information, so it needs a deadline or a fresh request.
- Corrected in his recap: use the API terms (offer request, expiry); explain why the deadline exists; a webhook tells the store's server, and the store must then inform the customer.
- Parked for Module 3: is an offer a firm promise before its expiry?

### Module 2 (opened 2026-12-17)
- Done. search.py searches LHR -> JFK, filters Duffel Airways by owner.iata_code == "ZZ", prints price and expiry, stops on status >= 400.
- Bugs he worked through: search() never called; 401 because .env was not loaded outside the VS Code debugger (fixed with python-dotenv); sample request had an unrelated second slice (1 offer vs 83 after the fix); KeyError 'data' on failed requests; `!= 200` would treat a 201 booking as a failure, inviting a double booking.
- Explained to him, not derived: why build against Duffel Airways (other airlines' sandboxes are outside Duffel's control).
- Not covered yet: what the Duffel-Version header is for. Success status code of a search not yet reported by Jay.

### Module 3 (opened 2026-12-17)
- Settled: an offer is NOT a firm promise before expiry. LHR -> STN showed one offer id go from 32.23 to 42.23 GBP. He first compared two separate searches (two ids), then fixed it with GET by id.
- Settled: on a price change, tell the customer the new price AND get their agreement; on a gone offer (LGW -> LHR, 422 offer_no_longer_available) run a new search. Use the error `code`, not title/message/type.
- Corrected: he thought the old price was still a valid offer; it is an old copy of the same offer.
- Done: check_offer(saved_offer) returns same / changed / gone; search() is called outside it. Small leftover: the not_found and else branches still print and return None instead of returning "error".
- Teaching note: describing the refactor in words did not land; a small target test with expected output did.

### Module 4 (opened 2026-12-17)
- Part 1 done: book.py booked ord_0000BDYAaKw1dL6jptS3lY (ref O4NXBE). Payload combines offer data, customer details, and the passenger id Duffel assigned at search time.
- Part 2, timeouts: his first answer was "a timeout means not booked". He then worked out that a retry could double-book and that the code must look up the result first, by offer_id (GET /air/orders?offer_id=...), the one id held before sending.
- Proved the lookup with a known-good order before trusting empty lists.
- Experiment: timeout=0.1 gave a read timeout and no order in 30s; a timeout just under the normal duration (booking takes < 0.5s in test mode) gave a read timeout AND a real paid order, ord_0000BDYDickqS9VkqkbADG (ref YJ7JRL, 228.53 GBP). Good story for the call.
- He settled on checking for 130s (Duffel's 120s maximum plus margin) while the customer sees "processing, please wait".
- LHR -> LGW returns 502 airline_unknown, which is NOT a clear "not booked": the docs say contact support (with request_id) and do not retry. Rule: repeat lookups freely, never repeat a purchase until the first outcome is known.
- Done (code reviewed, outputs of the last three runs not pasted): book.py separates booked / found after timeout or 5xx / never found / rejected.
- Small leftovers: add "do not book again" to the never-found message; loop is 30s for testing, 130s for real; a failed lookup would still crash on KeyError 'data'; booking code at the bottom of book.py is not behind `if __name__ == "__main__":`.

### Module 5 (opened 2026-12-18)
- Flask was new to him; a working example of something different (/hello) that he adapted worked well.
- Done: webhook_server.py receives POST /webhooks; public address via `cloudflared tunnel --url http://localhost:5000` (the address changes on restart, so the webhook URL must then be updated); create_webhook.py subscribed to order.created and order.airline_initiated_change_detected; WEBHOOK_SECRET in .env; real order.created events arrive after book.py.
- Done: is_from_duffel() returns True for a real event and False for an unsigned fake.
- FINDING (good for the call): the docs show `X-Duffel-Signature: t=...,v1=...`, but his real events on 2026-12-18 arrived with `v2=`. The documented method (HMAC-SHA256 of "t.rawbody", lowercase hex) still verifies. Code that looks for the `v1` label would fail.
- Done: unsigned, forged and malformed events get 400; the signature check runs before anything else (he first had the duplicate check acting on unverified events, so a forged event could email the customer AND make the real one look like a duplicate; fixed and re-tested).
- Done: duplicates are recognised with idempotency_key and answered with 200 (an error would make Duffel retry, for up to 72 hours per the docs).
- Experiment: POST /air/webhooks/events/{id}/actions/redeliver resent the event with the same id, idempotency_key and created_at; only the signature and its timestamp changed.
- Known limit: handled events live in an in-memory set, lost on restart; a live system needs a database.

### Module 6 (opened 2026-12-18)
- Booked ord_0000BDZeoctUArOAW8jh32 (ref KNNR2Z) on LHR -> LTN; check_changes.py returns the change.
- Done 2026-12-18: check_changes.py picks the latest change by created_at, shows BEFORE/AFTER, offers the choices from available_actions, and accepts; action_taken went from None to accepted. He decided the customer must choose, not the code.
- Observed: the first run showed 06:00 -> 07:00, a later run 20:00 -> 21:00. It looks like each fetch on this test route stacks another one-hour delay.
- WARNING: do not call the changes list from the webhook handler on LHR -> LTN. Each fetch creates a change, which fires a webhook, which would fetch again: an endless loop.
- Leftovers: menu prints double numbers; an order whose only action is `update` would loop forever in request_user_input; change/cancel do nothing; no error check on accept; pair idempotency_key with type.
- Closed with: the event alone is not enough for the email; the server must fetch the change (aic id, for the times) and the order (for the passenger's name and email).
- Backup for missed webhooks: GET /air/orders has a requires_action filter for orders with unanswered airline changes.

### Module 7 (opened 2026-12-18, planned for the weekend)
- Pending: a two-minute spoken story of the integration, in his own words: what he built, one problem he found, how he solved it.
- Material: the timeout that still created a paid order; v2 vs v1 signature label; the forged event that could block a real one; the simulated airline change firing a webhook.
- Then: customer-style practice questions, one at a time.

## Doc references
- Test mode: https://duffel.com/docs/api/overview/test-mode
- Scripted test routes: https://duffel.com/docs/api/overview/test-your-integration
- Receiving webhooks: https://duffel.com/docs/guides/receiving-webhooks
- Airline-initiated changes: https://duffel.com/docs/api/airline-initiated-changes

- Response handling: https://duffel.com/docs/api/overview/response-handling
- Offers: https://duffel.com/docs/api/offers

## Open points
- ANSWERED 2026-12-18: fetching the changes for a LHR -> LTN order in test mode DID fire order.airline_initiated_change_detected to his server. The docs he and Claude read do not mention this.
- The event carries only the order id and aic_id, not the new times, so the code must fetch the change. Its idempotency_key was an `orr_...` id.

Never store the access token in this folder's tracked files or in chat.
