# PCL Cursor Positioning

> PCL 5 Printer Language Technical Reference Manual, Part II, Chapter 24 "Programming Hints"; PDF pages 337-337.

<!-- PDF page 337 -->

Horizontal (decipoint, dot and column) positioning ignores margins,
and therefore can be used to move the cursor anywhere along the
present line.

When performing cursor positioning with decipoints, PCL Units, or
rows and columns, do not use margins. Margins are intended for print
and space (i.e., CR, LF, FF) applications.

Vertical (decipoint, dot and row) positioning allows the cursor to be
moved into the perforation region.

The top margin is the reference point for absolute vertical positioning.
The left edge of the logical page is the reference point for absolute
horizontal positioning.

The current active position (CAP) is the reference point for relative
vertical and horizontal positioning.

Refer to Chapter 6 for more information on cursor positioning.
