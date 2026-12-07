# Day 1 data notes

Handbook commit: `28ae6b0` (checked out 2026-12-07). Numbers below are for this commit.

## Corpus stats

| Department | Files | Words |
| --- | ---: | ---: |
| security | 392 | 293,686 |
| company | 248 | 259,536 |
| engineering (development + workflow only) | 146 | 178,849 |
| legal | 113 | 251,606 |
| finance | 73 | 87,775 |
| people-group | 67 | 143,894 |
| total-rewards | 25 | 61,243 |
| communication | 10 | 33,085 |
| people-policies | 9 | 31,657 |
| **Total** | **1,084** | **~1.34M** |

- Longest files: `communication/_index.md` (22,898 words), `people-group/talent-assessment.md` (13,345), `legal/subscription-agreement/index.md` (11,427).
- 47 files have fewer than 20 words.
- 357 files contain Markdown tables.
- Security and company are ~60% of the files, so retrieval may be biased toward them. Keep this in mind when reading eval results.

## Non-content markup

### 1. Front matter

- **Where:** between the two `---` lines at the top of a file.
- **Example** (`finance/expenses.md`):

  ```yaml
  ---
  title: Global Travel and Expense Policy
  ---
  ```

- **What it is:** page metadata in YAML. `title` is in 1,080 of 1,084 files; `description` in 586; a few have `controlled_document`, `tags`, `status`.
- **Decision:** not body text. Parse it with a YAML parser; store `title` (and `description` if present) as chunk metadata and prepend the title to each chunk, because the title says what the chunk is about.

### 2. Hugo shortcodes

- **Where:** anywhere in the body. Two syntaxes: `{{< name ... >}}` (105 files) and `{{% name ... %}}` (114 files). Both are template calls that the website expands when it builds the page; in the raw file they are just markup.
- **Example** (`finance/expenses.md`, line 5):

  ```text
  {{% alert title="This is a Controlled Document" color="danger" %}}
  Inline with GitLab's regulatory obligations, changes to controlled documents must be approved ...{{% /alert %}}
  ```

- **Most common:** `details` (131, a collapsible block), `youtube` (94, an embedded video), `alert` (82, a coloured box), `panel` (46), `include` (34, pulls in another file), `label`, `card`.
- **Decision:**
  - Paired shortcodes that wrap text (`alert`, `details`, `panel`, `card`, `note`): remove the opening and closing tags, **keep the text inside**. That text is real content.
  - Standalone shortcodes with no useful text (`youtube`, `include`, `performance-indicators`, `member-by-gitlab`): remove the whole tag.

### 3. Style attributes like `{.h2}`

- **Where:** on its own line right **below** a line of text, 29 times in total (`{.h2}` 11, `{.h3}` 9, `{.h4}` 5, `{.h1}` 3, `{.lead}` 1).
- **Example** (`finance/_index.md`, lines 5–6):

  ```text
  Welcome to the GitLab Finance Handbook
  {.h2}
  ```

- **What it is:** a Markdown attribute. It gives the line above it the CSS class `h2`, so the site *displays* it like a level-2 heading, but in Markdown it is still a normal paragraph.
- **Decision:** delete the `{.xx}` line. For heading-based chunking (Day 4), treat the line above `{.h2}` as a level-2 heading, otherwise the heading path will miss it. Rare enough (29 places) that simply deleting it is also acceptable for Day 2.

### 4. Inline HTML (bonus)

- **Example** (`finance/_index.md`): `<i aria-hidden="true" class="fab fa-gitlab fa-fw"></i> Quick Links` — an icon tag.
- **Decision:** strip HTML tags, keep the text.

## Short files (< 20 words)

- Most are stubs pointing to GitLab's **internal** handbook, e.g. `finance/payroll.md`: "Please refer to the Payroll internal handbook page <https://internal.gitlab.com/...>", or a page that is only a shortcode (`finance/finance-team-performance-indicators.md`).
- **Decision:** skip files with fewer than 20 words of body text after cleaning. They contain no answer, only a link we cannot follow, and would add noise to retrieval.
- Note for the eval set: questions about payroll or sales commission cannot be answered from this corpus. They are good candidates for **unanswerable** questions.

## Open questions

- Tables: 357 files have them. Day 4 keeps a table whole in one chunk, but what if one table is longer than the chunk size?
- `include` shortcodes pull in content from other files. Do we lose content by deleting them? (Check a few on Day 4.)
