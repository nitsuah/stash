# VMT source notes

What the two `.vb` files do, read from the code. Neither runs as written. `VMT.accdb` in this folder was not opened, so these notes rest on the two `.vb` files alone.

## `event-log.vb`: write a change to the log

A template for logging one edit. It stamps the time and Windows user, builds a description from the step name, field, old value and new value, and inserts it into the `Log` table. `CellField`, `IntVal` and `FinVal` must be set by the calling form, and `"CURRENT STEP NAME"` is a placeholder.

**To make it run:** wrap it in a `Sub`, drop the `Set` before `TempVars!Step`, and add the missing `)` after the column list in the `INSERT` statement.

## `import-comments.vb`: outline of a comment import

`CommImp` is pseudocode. Its comment block describes the intent: pick a file, load it into the `CommTmp` table, then copy rows with a UUID into `Comments`. The import and the SQL it mentions are not in the file.
