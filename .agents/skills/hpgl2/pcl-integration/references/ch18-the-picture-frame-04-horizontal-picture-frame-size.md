# Horizontal Picture Frame Size

> PCL 5 Printer Language Technical Reference Manual, Part II, Chapter 18 "The Picture Frame"; PDF pages 36-37.

<!-- PDF page 36 -->

This PCL command specifies the horizontal dimension of the window
to be used for printing an HP-GL/2 plot.
          <Esc>*c#X

          #    =Horizontal size in decipoints (1/720th inch)

Default         = width of the current logical page
Range           = 0 - 32767 (valid to 4 decimal places)

Note          The horizontal dimension specified is parallel to the PCL X-axis
when the print direction is set to 0 degrees (the default).

Using this command defaults the location of P1 to the lower left
corner of the picture frame, and P2 to the upper right corner of the
picture frame. It also resets the soft-clip window to the PCL Picture
Frame boundaries, clears the polygon buffer, and updates the
HP-GL/2 pen position to the lower-left corner of the picture frame
(P1), as viewed from the current orientation.

If no horizontal picture frame size command is used, the printer
defaults the picture frame size to the logical page width. A parameter
value of 0 or the PCL reset, UEL, page length, paper size, or
orientation commands default the horizontal picture frame size.

If an HP-GL/2 plot size is specified, the horizontal picture frame size
is used to determine the horizontal scaling factor used for scaling the
image to fit in the picture frame.
<!-- PDF page 37 -->

Example:
To specify a horizontal picture frame size of 5 inches, send:
          <Esc>*c3600X

(5 in. x 720 decipoints/in. = 3600 decipoints).
