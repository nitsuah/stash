# Sampler source notes

What each file in [`source/`](./source/) does, read from the code. `sampler.accdb` in this folder was not opened, so these notes rest on `source/` alone and none of this has been run. The [README](./README.md) lists the individual click functions and their screen coordinates.

## Before relying on the output

- `RandomGen` only draws page numbers when a document has 30 pages or fewer. For longer documents it does nothing.
- It never calls `Randomize`, so VBA returns the same sequence in each new session. It can also draw the same page twice.
- After drawing, it tries to write the pages out using variables that are not set in that function, so that step would fail.
- `FindMatchingValue`, meant to reject repeats, has no effect.

Do not treat this as a working audit sampler without fixing these.

## Requirements

Windows, Microsoft Access, Adobe Acrobat (the path to Acrobat 11 is hard-coded), and a screen layout matching the fixed click coordinates. Tables used: `Notices` (`ID`, `NoticeType`; IDs must run 1, 2, 3 with no gaps), `RandInts`, `Calibre`, `Log`, and the saved query `randrefresh`.

## `form-upload.vb`: the main screen

| Control | Handler | Does |
| --- | --- | --- |
| Choose file | `Command0_Click` | Pick one PDF; the dialog starts in `Desktop\RandGen\archive\`. |
| Run | `Command10_Click` | The whole run, below. |
| Pointer | `Command33_Click` | Show the mouse coordinates. |
| Test | `Command38_Click` | Call `RandomGen(50)`, which does nothing (see above). |
| Pixel | `Command70_Click` | Show the colour under the mouse. |
| (load) | `Form_Load` | `BuildBatcherHome`: create the working folders and copy two setup files from a hard-coded shared drive. |

A run copies the PDF into `Desktop\RandGen\temp\notices\<type>\` for each notice type, opens each copy in Acrobat, drives the Acrobat action with mouse clicks and keystrokes, calls `NoticeChunker`, and reports the elapsed time. The `ErrorHandler` label is never switched on with `On Error`, so errors show the default VBA dialog.

## `mouse-move.vb`: automation and sampling

- **Clicks:** one procedure per fixed screen position, using Win32 `SetCursorPos` and `mouse_event`.
- **`PDFActionRun`:** runs the Acrobat action for one notice type, typing the four-character type code into its search box. It waits fixed times rather than detecting completion; `WG30` and `WG32` wait longer.
- **`NoticeChunker`:** for each type, opens `<type>_extracted.pdf`, records its page count and calls `RandomGen`. It stops at the first file it cannot open. Combining and moving the results is only a comment.
- **Helpers:** `Pause` (busy wait), `OpenPDF` / `OpenFWS`, `GotPixel`, `WHEREDICLICK`.

## `form-calibration.vb`: calibration screen

On load it adds a `Calibre` row for the current Windows user and resets that user's three step flags, asking first if all three are already filled in. One button opens `test.pdf`; another opens the Acrobat sequence file and clicks through importing it. `OnCalibrate` writes a confirmation to `Log`; nothing in these files calls it.
