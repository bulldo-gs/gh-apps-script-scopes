# Review Apps Script OAuth scope changes

Compare the explicit `oauthScopes` declarations in every committed `appsscript.json` between two Git revisions. Use it when reviewing an add-on release or a pull request spanning several Apps Script projects.

## Install and run

Requires GitHub CLI, Git and Python 3.8 or later. From your local Apps Script repository:

```sh
gh extension install bulldo-gs/gh-apps-script-scopes
gh apps-script-scopes main HEAD
```

For a pull request, use the shared ancestor as the base to exclude unrelated changes that have landed on the target branch:

```sh
gh apps-script-scopes "$(git merge-base origin/main HEAD)" HEAD
```

Use `--repo ./my-addon` to select a local checkout and `--json` for structured output. The base is required, and the newer revision defaults to HEAD. Commit any manifest edits you want included. The command reads Git objects and does not contact Google or change the project.

## Try it with a real change

Google added the Chat space creation scope to one sample. Run the comparison on the upstream history:

```sh
git clone https://github.com/googleworkspace/apps-script-samples.git
gh apps-script-scopes '0b0d728^' 0b0d728 --repo apps-script-samples
```

Of 50 manifest paths, only `chat/advanced-service/appsscript.json` changed its declarations. The added string was `https://www.googleapis.com/auth/chat.spaces.create`. In a second example, comparing `'e97e4d4^'` with `e97e4d4` reports the removal of `https://www.googleapis.com/auth/script.locale` from the Gmail sentiment analysis sample. [Chat change](https://github.com/googleworkspace/apps-script-samples/commit/0b0d7287b334c5ce0332c4255e70850918320cb3) · [Gmail change](https://github.com/googleworkspace/apps-script-samples/commit/e97e4d4fbe2691720c6c6c7cc9c9e9e02221280c)

## Reading the review

- A plus or minus identifies a scope string newly present or absent in the explicit declarations. Apps Script can infer scopes when the field is omitted. A transition from explicit to inferred leaves actual authorization unknown.
- An explicit empty list and an omitted field appear as distinct states. A newly created or deleted manifest also has its own state. Renames appear as removal and addition at their respective paths.
- If a manifest previously declared the read-only Sheets scope and newly declares the full Sheets scope, the command flags that transition for review. Other scope strings are reported literally. Duplicate entries and order changes have no effect.
- A clean diff and a diff with changes both exit successfully. Invalid revisions, unreadable Git objects and malformed changed manifests produce an error. Unchanged Git blobs are skipped.
- To assess actual access or whether a user will see an authorization prompt, consider the code, execution identity, scopes inferred by Apps Script and prior user grants. [Apps Script authorization](https://developers.google.com/apps-script/guides/services/authorization) · [Sheets API scopes](https://developers.google.com/workspace/sheets/api/scopes)

Published by [bulldo.gs](https://bulldo.gs) under the MIT license.
