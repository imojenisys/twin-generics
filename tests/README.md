# Generic compiler probes

Each .twin file stands alone so a failing case can be shared without installing
the library. Run from the repository root with Python 3.12 on Windows.

    python tests/run.py --ide "C:\path\to\twinBASIC"

The directory must contain twinBASIC.exe and its console project template.
You can also set TWINBASIC_HOME. Use --bits 32 or --bits 64 to limit the run.
The runner embeds each source in a temporary copy of the Beta 1046 template,
builds an executable and checks its result. A template change may require an
update to the runner.

Both probes passed on Beta 1046 for Win32 and Win64.

- specializations.twin interleaves 1,000 additions to each of two differently
  typed lists and checks every value through the default member.
- nested.twin reuses a single generic pair variable for 1,000 additions by
  reference. Reading back every pair checks that earlier copies survived
  mutation and array growth, including the managed String field.

These tests compile the types and their consumers together. They do not
establish package import behaviour, object ownership or type inference.
