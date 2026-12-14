# IW, Input Window

> PCL 5 Printer Language Technical Reference Manual, Part II, Chapter 19 "The Configuration and Status Group"; PDF pages 75-78.

<!-- PDF page 75 -->

 RO, Rotate Coordinate System

 SC, Scale

IW, Input Window
This command defines a rectangular area, or window, that
establishes soft-clip limits. Subsequent HP-GL/2 drawing is
restricted to this area. Use IW to restrict printing to a specified
area on the page.

        IW XLL,YLL,XUR,YUR[;] or

        IW [;]

Parameter           Format     Functional Range Default

XLL,YLL,XUR,YUR current         -2^30 to 2^30 - 1       PCL Picture Frame
                units

The printer interprets the command parameters as follows.

-  No Parameters — Resets the soft-clip limits to the PCL Picture
    Frame limits.
-  X,Y Coordinates — Specify the opposite, diagonal corners of
    the window area, usually the lower-left (LL) and upper-right (UR)
    corners. Coordinates are interpreted in the current units: as
    user-units when scaling is on; as plotter units when scaling is off.
When scaling is on, subsequent changes to P1 and P2 move the
window in relation to the physical page, but keep the same user
coordinate locations. However, sending a subsequent SC command
binds the window to its equivalent plotter units. The window does not
change with any subsequent IP or IR commands.
<!-- PDF page 76 -->

When you turn on the printer, the window is automatically set to the
PCL Picture Frame boundaries. You can define a window that extends
beyond the picture frame, however the printer cannot print vector
graphics beyond the effective window. All programmed pen motion is
restricted to this area. For more information, refer to “Windowing:
Setting Up Soft-Clip Limits” at the beginning of this chapter.

Figure 19-12The Effective Window

If the window falls entirely outside of the PCL Picture Frame, no
image is drawn. The IW command remains in effect until another
IW command is executed, or the printer is initialized or set to default
conditions.

The following example draws a label, then establishes a window and
again draws the label along with a line. Notice how the line and label
are clipped after the window is established, but not before.

Table 19-15 Example: The IW Command
 <Esc>E                      Reset the printer.
 <Esc>%1B                    Enter HP-GL/2 mode.

 IN;                         Initialize HP-GL/2 mode.
<!-- PDF page 77 -->

Table 19-15 Example: The IW Command (continued)

SP1;                       Select pen number 1. Even though there
      is no physical pen, the SP command must
      be used to enable printing.

SI.2,.35;                  Set Absolute Character Size to .2 x .35 cm.

PA2000,3200;               Specify absolute plotting and move to
      location (2000,3200) (plotter units).

DT@,1;                     Define label terminator to be the “@”
      character, without printing the character.

LBTHIS IS AN EXAMPLE Print a label beginning at (2000,3200).
OF IW@;              (The label on the left is shown on two
lines —with a Carriage Return in the
middle of the text— for convenience in
this example. In an actual command
sequence, this label text should be all on
one line to print as shown in the plot at
the end of this example.)

IW3000,1300,4500,3700; Specify a soft-clip window (in plotter units).

PD2000,1700                Pen Down; print a line from the current
      pen position to (2000,1700). Current pen
      position at start of command is at the
      letter W baseline.

LBTHIS IS AN EXAMPLE Print the same label at (2000,1700). (This
OF IW@;              label should not contain carriage returns
to print as shown in the plot for this
example.)

PU3000,1300;               Pen Up and move to position (3000,1300).

PD4500,1300,4500,3700; Pen Down and begin drawing box
  indicating the soft-clip window.

PD3000,3700,3000,1300; Finish drawing the soft-clip window box
PU;                        Pen Up
<Esc>%0A                   Enter PCL Mode.
<Esc>E                     Reset the printer to end the job and eject
      the page.
<!-- PDF page 78 -->

Figure 19-13Example: IW command

Table 19-16

 Related Commands               Group

 IP, Input P1 and P2            The Configuration/Status Group

 IR, Input Relative P1 and P2

 RO, Rotate Coordinate System

 SC, Scale
