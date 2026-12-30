# RP, Replot

> PCL 5 Printer Language Technical Reference Manual, Part II, Chapter 19 "The Configuration and Status Group"; PDF pages 85-85.

<!-- PDF page 85 -->

This command is ignored by the printer; to eject a page, the printer
must be in PCL printer language mode. The following commands
cause a conditional page eject; a page is ejected if there is any
printable data in the print buffer:

    -   <Esc>E Reset
-  UEL (Universal Exit Language)
-  Flush All Pages
-  Page Length
-  Page Size
-  Orientation
-  Paper Source
The PCL Form Feed control code causes an unconditional page eject
and advances the cursor position to the top of form on the next page.

Note     A page eject caused by any of the above commands except Paper
Source defaults the HP-GL/2 pen position.

To print more than one plot, use the Number of Copies command.
For information about printing more than one copy of an HP-GL/2
illustration, see “Number of Copies Command” in Chapter 4.
