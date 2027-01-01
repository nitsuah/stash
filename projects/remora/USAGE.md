# Remora source notes

What each file in [`source/`](./source/) does, read from the code. The Access database is not in the repository, so none of this has been run. Forms, tables and saved queries named below live in that database.

Most files are excerpts or design notes rather than importable modules. The "Caveats" lines say where the code differs from what it sets out to do.

## `file-batcher.vb`: load access requests from a tracker and a combined PDF

Button handler `Command130_Click`.

**Inputs** (TempVars set by the form): `SRtracker` (request number), `Filepath` (tracker spreadsheet with a `tracker` sheet), `FormPath` (one PDF with a page per user), `CompanyDD`, `SystemDD`.

**Steps**

1. Create `STORAGE\<SRtracker>\` on the file share and copy the tracker and PDF into it.
2. Log the batch in `AR_upload`, then ask before importing.
3. Empty `arb_tmp`, import the tracker sheet into it, and stamp company and system on rows that have a last name.
4. Run `arb_tmp_append` and `SetUserSystems`, rebuild `ard_tmp`, and build `ARD_loaded` with an auto-numbered `ID` and a `DocPath` of `<form name>_pg_<ID>.pdf`.
5. Ask, then split the PDF into one file per page with Adobe Acrobat.
6. Ask, then loop over the pages and show each target e-folder.
7. Run `ard_loader_append` and open `AR_batcher`.

**Caveats**

- Page files are numbered from 0 and `DocPath` from 1, so each record points at the next user's page and the last one points at a file that does not exist. Check this before reusing the code.
- The copy in step 6 is commented out. No file is moved, although the closing message says the files were.
- The "destination is read-only" branches test the folder path with `FileExists`, which is false for a folder, so they never run.
- If the PDF cannot be opened the handler exits with Access warnings still off.

## `sat-rob-loader.vb`: load other signed forms

The same pattern for a second document type, without PDF splitting. The file has no `Sub` wrapper.

**Inputs:** `SRtracker`, `Filepath`, `FormPath`, `CompanyDD`, `DocTypeDD`.

**Steps:** create `STAGING\<SRtracker>\`, copy both files, log to `sat_upload`, ask, import the tracker into `sat_tmp`, stamp company, document type, document path and today's date, build `sat_loaded` with an auto-numbered `ID`, run `sat_loader_append` and `SetUserSystems`, then open `SAT_batcher`.

## `search-bar.vb`: search and export the roster

- `cmdSearch_Click` jumps to the first record whose `FLN` field contains the search text, or says "Not Found". A double quote in the search text breaks the filter.
- `Command661_Click` exports the `APP_ROSTER` form to `.xls` under `W:\REMORA\EXPORTS`. The file name is derived from the form's current filter plus the date. It asks for confirmation and then opens the folder.
- `Form_Current` and `Form_Load` maximize the window.

## `audit-log.vb`: record a field change

Three events on a `Status` field: on click, remember the field name and old value; before update, remember the request item and editor; after update, write a row to `ReqLog`.

**Caveats:** the editor assignment is unfinished. The new value (`FinVal`), `Field` and `ReqRef` are never set, so the logged row would be incomplete. `GetCurrDate` is not defined here.

## `doc-links.vb`: open a stored document at a page

Notes showing the `file:///...pdf#page=N` link form, and a fragment that opens `ard_loaded.DocLink` in Internet Explorer. It ends with two unrelated queries from the batcher.

## `global-lookup.sql`: one list of user names across systems

A `UNION ALL` over the application roster, two extended user tables and two directory extracts, returning the user name and a `Type` column naming the source. Names present in several systems appear once per system.

## `import-cleanup.vb`: design notes only

Pseudocode, not valid VBA. It describes two intentions: remove the current user's half-imported rows when the import wizard is abandoned (rewriting `\\ntfs\` paths to `Z:\` on the way), and `HealthCheck`, which would flag each record whether its document path still resolves.
