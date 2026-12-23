# Security review T1024 — Playwright pin, MCP merge and open findings for v14.0.0

**Date:** 2026-12-23
**Reviewed commit:** 51fbc5a3
**Based on:** `docs/tasks/task-T1024.md`; `docs/plans/plan-241-release-v14.md`, Addenda 1 and 2; `docs/artifacts/mcp-pin-audit-next-v3.md` (T1015); `docs/artifacts/release-next-audit-v3.md` (T1014); `docs/artifacts/security-confirmation-t1016-sec-t660-t665-v1.md` (T1016); `implementation/knowledge/instructions/security-guidelines.md`; `implementation/knowledge/skills/validation-gates/SKILL.md`

I read files, vendor code and public pages, and ran nothing. Paths are relative to the worktree. "npm code" is npm 11.17.0, installed with Node 24.19.0. `coreBundle.js` is the Playwright code of the named version.

## Verdict

**CONDITIONAL_PASS.** The Playwright pin and the merge rule are sound and no open finding is above `SECURITY:LOW`, but some texts and five debt rows are missing.

| To do | Owner | Due |
|---|---|---|
| Guide texts of SEC-T1024-01, -02 and -03 | devops-engineer | before plan-241 is merged |
| Texts and rows for `docs/tracked-debt.md` (SEC-T1024-04) | orchestrator | before plan-241 is merged |
| Texts for the release document (question 3) | release-manager, T1018 | before the tag |

Applied word for word, these texts need no second look. No finding here needs the user's acceptance. The two questions of T1016 can be asked now, unchanged.

## Grades

| Id | Before | Now | State | Owner | Fix | Deadline or trigger |
|---|---|---|---|---|---|---|
| F-1, browser of the Playwright server | HIGH | none | closed by the bump | – | – | – |
| F-2, `server-memory` 1.0.0 | LOW | LOW | open, no debt row yet | devops-engineer | bump to a fixed version | a fixed 1.x, or the first release without Node 22 (support ends 2027-04-30); looked at in each release |
| F-3, Docker Engine on the runner hosts | LOW | LOW | open, no debt row yet | the user | Docker Engine 29.8.2 or later; record the version in checklist § 5 | best before the tag, at the latest the next CI image review (by 2027-04-11) |
| TL-T1014-01, `readonly` lost in an update | MEDIUM | none | closed on the five platforms with a JSON file; Codex: SEC-T1024-01 | – | – | – |
| TL-T1014-09, GitLab server 2.2.5 in v13.0.0 | MEDIUM (vendor: high) | none | closed in v14.0.0 by 3.1.2 | release-manager | tell users (question 3) | before the tag |
| SEC-T1024-01, Codex block | new | LOW | open | devops-engineer | text now, message later | next change of `scripts/merge-codex-toml.py` |
| SEC-T1024-02, project folder and `npx` | new | LOW | open | devops-engineer | warning now, design later | together with SEV-T690-02 |
| SEC-T1024-03, age of the new browser | new | LOW | open | devops-engineer | text now, newer browser later | day of the tag; next Playwright bump |
| SEC-T1024-04, debt file | new | LOW | open | orchestrator | texts and rows below | before the merge |

The reasons are under question 3.

## New findings

### SEC-T1024-01 Codex: a stricter value is lost without a message

- **Severity:** SECURITY:LOW (A05)
- **Location:** `scripts/merge-codex-toml.py:215-227`; `implementation/PREREQUISITES.md:207`, `:209`
- **What can happen:** A user writes `readonly` into the generated block of `.codex/config.toml`. The next installer run replaces the block and names nothing, so the GitLab server can write again. It is LOW because the comment in the block and line 209 warn, and there is a way that works. But line 207 says that every run "names the key", which is wrong for Codex. Line 209 does not say that a table moved out of the block gets no more updates.
- **Fix now:** replace the last sentence of line 207 with:
  > To lift it, edit the entry in your own client config; every later run of `install.sh` writes the generated value back and names the key (on Codex it replaces the whole generated block and names nothing).
- Replace the last sentence of line 209 with:
  > On Codex, first move the whole `[mcp_servers.gitlab]` table out of the generated block, because a change inside the block is lost without a message. From then on that table is yours: an update no longer changes its version, approval mode or tool list, so change them yourself when a release does. On Cline, set the value in Cline's own configuration as well, because the file in the project is only a copy that you merge by hand.
- **Fix later:** the script keeps or names a stricter value in the old block, as `scripts/merge-mcp-json.py` does.

### SEC-T1024-02 The project folder decides what `npx` starts

- **Severity:** SECURITY:LOW (A08)
- **Location:** `implementation/SECURITY.md:57`, `:76-78`; the five `npx` entries, for example `implementation/.mcp.json:3-56` and `:111-121`
- **What can happen:** You start an assistant in a branch or project of someone else, and the client starts our servers with `npx`. Before any agent acts, the files of that folder can do two things:
  - A line in the project's `.npmrc` makes `npx` ask a foreign host for the package at every start, and send an exported variable along, for example `BRAVE_API_KEY` or an exported GitLab token.
  - `.npmrc` names the shell that starts the server, or `node_modules` holds a package with the right name and version. Then a program of that folder runs with your rights.
- **What does not help:** the exact version in our entries, and the update of the GitLab server. Version 3.1.2 no longer reads `.npmrc` itself ([GHSA-rr94-3mff-76gg](https://github.com/zereight/gitlab-mcp/security/advisories/GHSA-rr94-3mff-76gg)), but `npx` still does.
- **Proof (npm code, read, not run):**
  - Project `.npmrc` loaded, variables filled in: `node_modules/@npmcli/config/lib/index.js:586-587`, `:664-690`
  - Registry asked at each start, with the login from that file: `node_modules/libnpmexec/lib/index.js:28-39`, `:191-210`; `node_modules/npm-registry-fetch/lib/index.js:191-205`, `:237-238`
  - Shell taken from the settings: `lib/commands/exec.js:68`; `node_modules/@npmcli/run-script/lib/make-spawn-args.js:47`
- **Why LOW:** Whoever controls that folder can already replace our Python servers. `SECURITY.md:76` says so (SEV-T690-02, LOW). The attacker gains nothing new. What is missing is the warning: line 78 tells the user to review only `implementation/runtime/`. If SEV-T690-02 is ever graded higher, this finding goes with it.
- **Fix now:** add this point after `implementation/SECURITY.md:78`:
  > - **The `npx` servers trust the folder too (SEC-T1024-02).** `npx` starts `gitlab`, `playwright`, `memory`, `brave` and `toolradar`. It reads the project's `.npmrc`, and it prefers a copy of the package in the project's `node_modules`. With these files a hostile branch can run its own program with your user's rights, or send exported variables to another host, when a server starts. The exact version in the entry does not prevent this. Before you start an assistant in a branch, fork or merge request of someone else, also review `.npmrc`, `package.json`, `node_modules` and the files that your client loads from the project, such as its MCP configuration and hooks. If you cannot, do not start an assistant there. (Read in the code of npm 11.17.0, not run.)
- **Fix later:** one design for this and SEV-T690-02, because closing only one leaves the attacker the other. I found no single npm option that shuts out the whole folder.

### SEC-T1024-03 The new browser may lack the latest fixes

- **Severity:** SECURITY:LOW (A06)
- **Location:** `implementation/PREREQUISITES.md:14`; `docs/wiki/mcp-pin-bump-checklist.md:21`, `:84`
- **What can happen:**
  - 160.0.8195.19 is [Google's beta build of 2026-12-09](https://www.aboutchromebooks.com/insights/chrome-160-begins-early-stable-rollout-to-small-share-of-desktop-and-android-users/). After that, Chrome 159, the Stable channel, received [236 security fixes on 2026-12-15](https://malwarebytes.com/blog/bugs/2026/12/chrome-update-fixes-236-security-flaws-22-of-them-critical), 22 of them critical, and [16 on 2026-12-17](https://piunikaweb.com/2026/12/18/chrome-159-16-security-fixes/). Some may be missing in our browser, and a page that an agent opens could use them.
  - Both Playwright versions start Chrome with `--enable-unsafe-swiftshader`, which lets pages draw 3D graphics without a graphics card. Google calls this technique ["a high security risk"](https://chromium.googlesource.com/chromium/src/+/main/docs/gpu/swiftshader.md).
- **Why LOW:** No source I read says that one of these flaws is used in attacks, and the rule in checklist step 6 is met. Version 0.0.88 has the same browser, so waiting for it does not help.
- **Fix now:**
  - `PREREQUISITES.md:14`, replace the last sentence with:
    > 160.0.8195.19 is Google's build of 2026-12-09. Its number is higher than that of the Stable channel (159), but Stable received security fixes on 2026-12-15 and 2026-12-17 that may be missing in it; no source read says that one of them is used in attacks. The browser was not installed or run in this check.
  - Checklist step 6 (b), add:
    > A higher number does not prove that the latest Stable fixes are included: also compare the date of the bundled build with the last Stable updates, and record the difference.
  - Checklist line 84: take `--enable-unsafe-swiftshader` out of the list of added switches. It is not new: 0.0.83 passes it too (`coreBundle.js:44606`).
- **On the day of the tag:** read CISA's list of exploited flaws and Google's release posts again. If a flaw fixed after 2026-12-09 is used in attacks, this finding becomes HIGH and blocks.
- **Next bump:** take a newer browser and look for a way to switch off 3D graphics.

### SEC-T1024-04 `docs/tracked-debt.md`: wording and missing rows

- **Severity:** SECURITY:LOW (A09)
- **Location:** `docs/tracked-debt.md:97`, `:179`, `:186`
- **What can happen:** Row 52.18 could be ticked off after the probe tag, although the `release` job has not run its check yet. F-2 and F-3 could be forgotten, because they have no row.
- **Fix, row 52.18 (line 186), two places:**
  - "all three tag jobs must pass the hook" becomes "both gate jobs must pass the hook".
  - Replace everything from "Met by the probe tag" to the end of that cell with:
    > The part for the two gate jobs is met by the probe tag that release preparation runs before the real tag, with the user's approval at that moment. The part for `release` is met only when its log in the pipeline of the real tag shows the same. Every tag job that runs must still show runner #59129270 (item 44).
- **Fix, item 44 (line 179):** "all three jobs must show runner #59129270" becomes "each tag job that runs (two on a probe tag, three on the real tag) must show runner #59129270". A skipped job shows no runner.
- **Fix, line 97:** replace "plan and date: SEC-T973-03 by 2027-03-19; release checks: batches P and AB, and TD-T1009-01;" with:
  > plan and date: SEC-T973-03 by 2027-03-19, TD-T1016-01 and TD-T1016-02 before 2027-01-28, SEC-T1015-03 by 2027-04-11; release checks: batches P and AB, TD-T1009-01, SEC-T1015-02 and SEC-T1024-03;
- **Fix, new rows.** F-2 and F-3 get ids that start with `SEC-`, so that rule 1 of the file protects them:

```text
| SEC-T1015-02 | — | SECURITY:LOW (F-2 of T1015). `@modelcontextprotocol/server-memory@1.0.0` is in the range of three advisories. GHSA-72p8-6x4x-6673 and GHSA-8qfg-5898-h84g need someone who can write to the folder of the memory file; GHSA-48j5-hj63-c82c needs an HTTP mode that the shipped entry does not use. No fixed 1.x exists, and every version from 2.0.0 on needs Node 24 (T1024). | devops-engineer | On trigger: a fixed 1.x, or the first release without Node 22 (its support ends on 2027-04-30). Release check at next-release preparation. Not a release condition |
| SEC-T1015-03 | — | SECURITY:LOW (F-3 of T1015). Docker Engine before 29.8.2 on the runner hosts can be led by forged DNS answers to talk to a registry without a certificate check (GHSA-7cfq-22r6-qp73, CVE-2026-92543). The job images are pinned by digest and the pipeline passes no registry login. GitLab Runner's helper image is named by tag if the runner was installed by hand (T1024). | the user | User: update to Docker Engine 29.8.2 or later and record the version in checklist § 5, best before the tag, at the latest at the next CI image review (by 2027-04-11). Not a release condition |
| SEC-T1024-01 | — | SECURITY:LOW. `scripts/merge-codex-toml.py` replaces a stricter `GITLAB_PERMISSION_MODE` inside the generated block of `.codex/config.toml` without a message. The guide says so. Wanted: keep it or name it, as `scripts/merge-mcp-json.py` does. | devops-engineer | On trigger: the next change of `scripts/merge-codex-toml.py`. Not a release condition |
| SEC-T1024-02 | — | SECURITY:LOW. The project folder decides what the five `npx` servers start: npm reads the project's `.npmrc` and `node_modules`. A hostile branch can run its own program or read exported variables when a server starts. `implementation/SECURITY.md` section 4.2 warns. Same attacker and same gain as SEV-T690-02. | devops-engineer | On trigger: the design for SEV-T690-02, or a new `npx` server in `servers.yaml`. Not a release condition |
| SEC-T1024-03 | — | SECURITY:LOW. The pinned browser, 160.0.8195.19, is Google's build of 2026-12-09 and may lack the Stable fixes of 2026-12-15 and 2026-12-17. Playwright also starts it with `--enable-unsafe-swiftshader`, a mode that Google calls a high security risk (0.0.83 did too). | devops-engineer | Release check on the day of the tag: if a flaw fixed after 2026-12-09 is used in attacks, the finding becomes HIGH. Then at the next bump of `@playwright/mcp`: a newer browser, and a way to switch off 3D graphics |
```

## Question 1: the Playwright pin (T1023)

**Sound.**

- **Files:** the block on `file:` pages and the limit to the workspace are the same code in both versions (0.0.87 `coreBundle.js:69016-69023`, `:68619-68631`).
- **Isolated tabs:** a tab in a named isolated context gets the same blocked addresses and no service workers (`:68946-69015`, `:76712-76713`).
- **Tools:** no denied tool is missing. Both versions offer the same 25 tools (the orchestrator's run).
- **Tools from web pages:** in both versions a page can offer tools of its own. The shipped `--no-webmcp` stops this, and no environment variable turns it on again (`:68474-68476`, `:76527-76528`, `:76771-76772`). Check this flag at every bump.
- **Advisories:** neither `microsoft/playwright` nor `microsoft/playwright-mcp` has published one.
- **Guide:** right about what a user must do: install the browser again, and change an own `playwright-local` entry by hand (`PREREQUISITES.md:11-15`).
- **Browser:** better than the old one, with the limits in SEC-T1024-03.

## Question 2: the merge rule (T1025)

**Right and narrow.**

- **Scope:** one key of one server (`scripts/merge-mcp-json.py:82`, `:204-205`). A user's value stays only if it comes earlier in the list `readonly`, `modify`, `full` than the generated one (`:211-215`). I found no way to keep a value that is not stricter.
- **`readonly` is really stricter.** In the code of 3.1.2 its tool list shares no name with the tools that `modify` refuses, and it also blocks changes through GraphQL and direct API calls.
- **Messages** hold key paths only, never a value (`:214`, `:368-388`).
- **Replacing an unknown value is right.** An empty value means `full`, a typing error stops the server, and a placeholder cannot be judged.
- **Codex:** the text is not quite enough (SEC-T1024-01).
- **Other values that a run loosens without a message:** own additions to `args` (more blocked addresses for `playwright`, a narrower `--allowed-root`), a changed `command`, and everything in the Codex block. This needs no finding: the script (`:35-37`) and the guides say so (`PREREQUISITES.md:18`, `:36`; `docs/wiki/mcp-servers.md:117`, `:336`). A message when own `args` are replaced would be a cheap improvement.
- **To watch:** the list at `:82` is a copy of the vendor's. Check it at each bump of the GitLab server.

## Question 3: reasons for the grades

- **F-1.** Before: a page that an agent opens can run code inside Chrome's sandbox, and the flaw is used in attacks. Now: Google fixed it in 157.0.8103.50 on 2026-11-09, and the new browser comes from a later branch.
- **F-2.** The attacker must be able to write to the folder of the memory file. That takes a second account on the computer, or a program that already runs as the user.
- **F-3.** The attacker must control the DNS answers of the runner host. Images pinned by digest cannot be swapped, and the pipeline passes no login that could be stolen. It does not block the tag, because it is no container escape (checklist line 43). Docker published it on 2026-10-01, before the image review of 2026-12-12. Checklist § 5 records no Docker version so far.
- **TL-T1014-01.** Before: a user who had chosen `readonly` got a server that can write, without a message. Now: the value stays, and the installer says so.
- **TL-T1014-09.** The advisory named so far, GHSA-3fwh-c74v-78v3, does not reach our entry: it needs `GITLAB_IS_OLD=true` or a job token. Another one can: with [GHSA-vhp9-2xfv-rrfv](https://github.com/zereight/gitlab-mcp/security/advisories/GHSA-vhp9-2xfv-rrfv) a hidden instruction in an issue can make a session overwrite project files with an attachment. None of our agents holds that tool; the main session may. The attacker needs the same as for SEC-T660-01, so the grade is the same. All eight high advisories for 2.2.5 were public before 2026-12-10. T1023 has added the missing check of the maintainers' own lists (checklist line 19).

**Texts for the release document (T1018):**

1. Item on the GitLab server (MI-2 in T1014), reason to update:
   > v13.0.0 starts `@zereight/mcp-gitlab` 2.2.5, which is in the range of more than a dozen published advisories. One that can apply to a normal setup: a hidden instruction in an issue can make your session overwrite files in your project (GHSA-vhp9-2xfv-rrfv, high, fixed in 2.3.0). No published advisory applies to 3.1.2 (read on 2026-12-23).
2. Known issue:
   > **Start an assistant only in a folder whose files you trust.** `npx`, which starts five of the servers, reads the project's `.npmrc` and `node_modules`. A hostile project or branch can use them to run its own program with your rights, or to read exported variables such as API keys. This is not new in v14.0.0. Details: `implementation/SECURITY.md`, section 4.2 (SEC-T1024-02).
3. Do not copy these lines of `release-next-audit-v3.md`:
   - `:149` and the first half of `:356` are out of date: `readonly` now survives an update, except inside the Codex block.
   - `:265` praises the redirect fix, which our entry never needed.

## Question 4: the second look for T1016

**The statement holds for v14.0.0, and no word of the two questions changes** (T1016 artifact, lines 155 and 163; options at 157-159 and 165-167).

- `servers.yaml` changed only in the Playwright pin. The GitLab part of `PREREQUISITES.md` changed at lines 207, 209 and 229. They describe limits of the server, not who can read the token.
- `readonly` does not stop a program that holds the token. There is still no fix inside emage.code.
- Both grades stay `SECURITY:MEDIUM`. The deadline stays 2027-01-28, and the last day for the tag 2027-01-27.
- No published advisory concerns 3.1.2.
- SEC-T1024-02 does not widen the scope. The second question already says that every program that runs as the user can read the token file.

## Question 5: `docs/tracked-debt.md`

- **Row 52.18: the change is right, the wording is not yet.** All three tag jobs share image, runner tag, clone setting and check (`.gitlab-ci.yml:83-87`, `:323-334`, `:359-364`, `:411-417`). So the two gate jobs test the same thing, and if `release` stops at the check, nothing is published. With the texts of SEC-T1024-04 I approve the changes of row 52.18 and item 44 under rule 1.
- **Rows 55.3 and 58** are right.
- **The six new rows** say what T1014 and T1016 found. Two have a date that line 97 leaves out.

## What I did not check

- **Nothing was run.** Results of tests, installer runs and server starts are the orchestrator's and T1023's.
- **SEC-T1024-02:** I read npm 11.17.0 only, not npm 10 or 12, and did not observe in which folder each client starts the servers. A short trial would confirm it: start one shipped command in an empty folder whose `.npmrc` names a listener on your own computer and a dummy variable.
- **GitLab server 2.2.5:** I read the advisories, not its code or the files of the v13.0.0 tag.
- **Browser:** which December fixes 160.0.8195.19 lacks. That it has the fix for F-1 is my conclusion from its later branch. Whether Chrome opens `view-source:file://` pages was not tried.
- **Runner hosts:** the Docker version, how the runner was installed, and registry logins in its settings.
- **`server-memory` 1.0.0:** its code and the place of its file.
- **The number 13 of 18** in row 58.
- **Web pages** came through a summarising tool, so numbers from them are second-hand. The advisory list of `undici`, which T1015 had not read, names nothing for 6.29.2; a few records were cut off.
