# Default Settings

> PCL 5 Printer Language Technical Reference Manual, Part II, Chapter 18 "The Picture Frame"; PDF pages 43-46.

<!-- PDF page 43 -->

When you enter HP-GL/2 mode, most vector graphics variables retain
their previous HP-GL/2 value. However, the following changes in the
PCL environment can affect the HP-GL/2 environment:

-  Resetting the printer (<Esc>E or control panel reset):
    • Executes an IN (Initialize) command
    • Defaults the PCL Picture Frame size
    • Defaults the PCL Picture Frame anchor point
    • Defaults the HP-GL/2 plot size
    • Defaults the PCL logical page orientation
-  A page size, page length, or orientation command:
    • Defaults the PCL Picture Frame anchor point
    • Defaults the PCL Picture Frame
    • Defaults the HP-GL/2 plot size
    • Defaults P1 and P2 (IP,IR commands)
    • Resets the soft-clip window to the PCL Picture Frame
      boundaries (IW command)
    • Clears the polygon buffer (PM0,PM2)
    • Updates the cursor to the lower-left corner of the picture frame
      (P1).
-  Redefining the PCL Picture Frame:
    • Defaults P1 and P2 (IP,IR commands)
    • Resets the soft-clip window (IW) to the PCL Picture Frame
      boundaries.
    • Clears the polygon buffer (PM0,PM2)
    • Updates the current pen position to the lower-left corner of the
      picture frame (P1)
-  Setting the picture frame anchor point:
    • Defaults P1 and P2 (IP,IR commands)
    • Resets the soft-clip window to the PCL Picture Frame
      boundaries (IW command)
    • Clears the polygon buffer (PM0,PM2)
    • Updates the current pen position to the lower-left corner of the
      picture frame (P1)
-  Setting an HP-GL/2 plot size:
    • Changes the picture frame scaling factor
<!-- PDF page 44 -->

As the printer enters HP-GL/2 mode for the first time since <Esc>E,
power-on, or control panel reset, all HP-GL/2 variables are at
their default settings, as determined by the Picture Presentation
Directives (the PCL Picture Frame Size, Picture Frame Anchor
Point, and HP-GL/2 Plot Size commands).

Table 18-2    Example: Creating a Simple Drawing

        <Esc>E                  Reset the printer.

        <Esc>&&l2A              Set the page size to letter.

        <Esc>&&l0O              Specify portrait orientation.

        <Esc>*c3600x3600Y       Specify a 5-inch wide by 5-inch high
                             PCL Picture Frame (5in. x 720
                             decipoints/in. = 3600 decipoints).

        <Esc>*p450x675Y         Move the cursor to the point you
                             desire as the picture frame anchor
                             point.

        <Esc>*c0T               Set the picture frame anchor point to
                             the cursor position.
<!-- PDF page 45 -->

Table 18-2   Example: Creating a Simple Drawing (continued)

<Esc>%1B              Enter HP-GL/2 mode with the cursor
                   (pen) at the PCL cursor position. In
                   this example, the cursor is at the
                   picture frame anchor point (450 dots
                   [1.5 in.] down from the top margin and
                   675 dots [2.25 in.] to the right of the
                   left logical page boundary).

IN;SP1;            Initialize HP-GL/2 command values
                   and select pen number 1 (black). (The
                   IN command moves the pen position
                   from the anchor point to the HP-GL/2
                   origin, the lower-left corner of the PCL
                   Picture Frame.)

SC0,100,0,100;     Set up user scaling so that P1 is (0,0)
                   and P2 is (100,100) (these points are
                   the lower-left and upper-right corners
                   of the PCL Picture Frame,
                   respectively).

PD100,0,100,       Draw a box marking the perimeter of
100,0,100,0,0;     the PCL Picture Frame.
<!-- PDF page 46 -->

Table 18-2    Example: Creating a Simple Drawing (continued)

        PU50,50;CI25;        Lift the pen and move to the center of
                             the PCL Picture Frame (50,50); draw
                             a circle with a radius that is 25% of
                             the picture frame width.

        <Esc>%1A                Enter the PCL mode with the cursor at
                             the current HP-GL/2 pen position.

        <Esc>E                  Reset the printer to end the job and
                             eject a page.

Note          Any line drawn along the border of the effective window will cause the
line to be clipped, producing a line width one-half of the defined pen
width. For example, all the lines drawn in the above example are half
the width of the other lines since they are clipped at the window
borders.
