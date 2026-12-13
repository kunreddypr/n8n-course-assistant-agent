# Webhooks and JSON

## Webhooks

A webhook is an HTTP endpoint that you expose so that another system can call you when something happens. It reverses the usual flow: instead of polling ("anything new?"), the source pushes an event to your URL. Typical examples: a payment was completed, a form was submitted, a learner asked a question in a chat widget.

In n8n the Webhook node creates that URL. It has two flavours:

- **Test URL** (`/webhook-test/...`): only listens while you click "Listen for test event" in the editor. Good for building.
- **Production URL** (`/webhook/...`): works only when the workflow is active.

A webhook can answer immediately ("Respond: Immediately") or wait until the workflow finishes and answer with the "Respond to Webhook" node. The second option is what you need when the caller expects the result of the workflow.

## JSON

JSON is the text format most APIs use. It has objects (`{"key": "value"}`), arrays (`[1, 2, 3]`), strings, numbers, booleans and null. Inside n8n every item flowing between nodes is a JSON object, and you read fields with expressions such as `{{ $json.question }}`.

## Good habits

- Validate the incoming JSON before using it: required fields, types, max length.
- Return a consistent response shape, including for errors.
- Never trust webhook input: it is data, not instructions.
