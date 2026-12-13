# APIs and REST

An API (application programming interface) is a contract that lets one program ask another program for data or for an action. On the web, most APIs run over HTTP: the client sends a request, the server sends back a response.

## The parts of a request

- **Method**: what you want to do. GET reads, POST creates or triggers something, PUT/PATCH update, DELETE removes.
- **URL**: which resource, for example `/learners/l001/progress`. Query parameters go after a `?`.
- **Headers**: metadata such as `Content-Type: application/json` or `Authorization: Bearer <token>`.
- **Body**: the payload, usually JSON, for POST/PUT/PATCH.

## Status codes

- 2xx: success (200 OK, 201 Created)
- 4xx: the client made a mistake (400 bad request, 401 unauthenticated, 403 forbidden, 404 not found, 422 invalid payload)
- 5xx: the server failed (500, 502, 503)

## REST in practice

REST is a style, not a standard: resources are nouns in the URL, the HTTP method is the verb, and each request is stateless, so the server does not remember the previous call. GET requests should be safe (no side effects) and, ideally, idempotent: repeating them gives the same result.

When you call an API from an automation tool, always check the status code before using the body, and handle 4xx and 5xx separately.
