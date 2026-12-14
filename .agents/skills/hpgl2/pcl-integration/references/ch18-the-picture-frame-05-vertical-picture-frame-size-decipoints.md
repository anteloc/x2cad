# Vertical Picture Frame Size (Decipoints)

> PCL 5 Printer Language Technical Reference Manual, Part II, Chapter 18 "The Picture Frame"; PDF pages 37-37.

<!-- PDF page 37 -->

This PCL command specifies the vertical dimension of the window
used for printing an HP-GL/2 plot.
          <Esc>*c#Y

          #     =Vertical size in decipoints (1/720th inch)

Default          = The distance between the default top and bottom
                   margins (the default text length)
Range            = 0 - 32767 (valid to 4 decimal places)

Note     The vertical dimension specified is parallel to the PCL Y-axis when
the print direction is set to 0 degrees (the default).

Example:To specify a vertical picture frame
size of 6.5 inches, send:
          <Esc>*c4680Y

(6.5 in. x 720 decipoints/in. = 4680 decipoints)
