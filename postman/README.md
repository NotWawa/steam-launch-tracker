# postman/

- `STEAM Project.postman_collection.json`: the API collection (committed).
- `STEAM Project - Local.postman_environment.json`: environment **template** with `baseUrl` and an empty secret `apiKey` (committed).

Postman does **not** watch this folder. Import the files (steps in `../docs/SETUP.md`), then type real keys into the environment's **Current value** inside Postman, which stays on your machine. If you export an environment that has real values in it, save it as `*.local.postman_environment.json`. Git ignores that pattern.

When you change the collection in Postman, export it again over the collection file (Collection → ⋯ → Export → v2.1) so Git tracks the change.
