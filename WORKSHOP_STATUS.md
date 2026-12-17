# Duffel API workshop: status

Format: Socratic. Jay writes all code; Claude asks one question at a time, reviews, and does not hand over solutions.
Goal: small test-mode integration before the Duffel Solutions Engineer call.
Assumed stack: Python 3.14 + requests + python-dotenv, VS Code, .venv; token in .env as API_KEY. Call date: not yet given.

## Syllabus
1. The model: offer request, offer, order (discussion) - DONE 2026-12-17
2. First search: auth, versioning, Duffel Airways (hands-on) - DONE 2026-12-17
3. Offers: choosing, expiry, price changes (hands-on) <- CURRENT
4. Booking an order: passengers, payment, failures (hands-on)
5. Webhooks: receiving, verifying, duplicates (hands-on)
6. Airline-initiated changes (hands-on)
7. Solutions Engineer round (discussion)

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
- Pending assignment, part 1: search LHR -> STN (scripted price change), pick one ZZ offer, re-fetch it by id, compare old and new price. Question: what should the code do when the price differs?
- Next, part 2: expired offer, route LGW -> LHR.
- To watch for: total_amount is a string; comparing expiry needs datetime.now(timezone.utc).

## Doc references
- Test mode: https://duffel.com/docs/api/overview/test-mode
- Scripted test routes: https://duffel.com/docs/api/overview/test-your-integration
- Receiving webhooks: https://duffel.com/docs/guides/receiving-webhooks
- Airline-initiated changes: https://duffel.com/docs/api/airline-initiated-changes

- Response handling: https://duffel.com/docs/api/overview/response-handling
- Offers: https://duffel.com/docs/api/offers

## Open points
- Docs read so far do not say whether the simulated airline change (LHR -> LTN) also fires the webhook. Test in Module 6.

Never store the access token in this folder's tracked files or in chat.
