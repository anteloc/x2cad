<!-- Generated contents. Numbers are lines in this file. -->
  - 20: Enlarging or Reducing a Picture
  - 83: Drawing Equal-Size Pictures on a Page
  - 151: Creating Mirror-Images
<!-- Source starts below. -->

# Using Scaling Effectively

> PCL 5 Printer Language Technical Reference Manual, Part II, Chapter 19 "The Configuration and Status Group"; PDF pages 54-63.

<!-- PDF page 54 -->

The following sections describe how to combine scaling and P1/P2
concepts to do the following.

-  Enlarge or reduce the size of a drawing
-  Draw equal-size pictures on the same page.
-  Create mirror-imaged pictures

### Enlarging or Reducing a Picture

The basic technique for changing a picture’s size is to scale the
printing area defined by P1 and P2, then move the locations of P1
and P2 to define a smaller or larger area. This is especially useful
when you want to print the picture on any portion of the page.

Note          Only scaled drawings (those using the SC command) are
enlarged/reduced when the P1/P2 locations change. Use PCL
Picture Frame scaling when importing HP-GL/2 images created
without the SC command (see “Automatically Adjusting the Image
Size” in Chapter 18).

To maintain the proportions of scaled plots, set P1 and P2 to define
an area with the sameaspect ratio as the original scaling rectangle.
For example, if the area defined by P1 and P2 is 3000 x 2000 plotter
units, its aspect ratio is 3:2. To enlarge the plot, set P1 and P2 to
define a larger area that maintains a 3:2 ratio.

The following example illustrates this technique using a square P1/P2
scaling rectangle with a scale of 0 to 10 for both axes. By definition,
a square always has an aspect ratio of 1:1. After drawing a circle
within the scaled area, the locations of P1 and P2 move to form a
new square area that maintains the 1:1 ratio. Note that the circle
printed in the new area is smaller but is proportionately identical.
<!-- PDF page 55 -->

Table 19-2   Example: Changing the Size of a Drawing
<Esc>%0B                Enter HP-GL/2 mode, using the default
picture frame size and anchor point.

IN;                     Initialize HP-GL/2 mode.

IP0,0,2000,2000;        Set P1 to be (0,0) and P2 to be
(2000,2000).

SC0,10,0,10;            Set up user-unit scaling to range from
(0,0) to (10,10).

SP1;                    Select pen number 1. Even though there
is no physical pen, the SP command
must be used to enable printing.

PA5,5;                  Begin absolute plotting from the center of
the square (5,5).

CI3;                    Print a circle with a radius of 3 user-units.

IP2500,500,3500,1500;   Input a new P1 and P2 position for
printing the smaller circle.

PA5,5;                  Begin absolute plotting from the center of
the new square (5,5).

CI3;                    Print the second circle with a radius of
3 user-units.
<Esc>%0A                Enter PCL Mode.
<Esc>E                  Reset the printer to complete the job and
eject the page.
<!-- PDF page 56 -->

Figure 19-4 Changing the size of a drawing

### Drawing Equal-Size Pictures on a Page

You may occasionally want to print more than one drawing on the
same page for a side-by-side comparison. This can be useful for
comparing parts, assemblies, layouts, or other similar information.
The easiest way to draw equal-sized

pictures on one piece of paper is to take advantage of the fact that
P2 follows P1 whenever you change the location of P1.

The following example illustrates this feature. The example locates
P1 and P2 on the left side of the paper and scales the area for the
first image. Then, for the second image, only the P1 location is
moved to the right side of the paper; P2 automatically tracks P1,
so the printing area retains the same dimensions as the first drawing.
The printed rectangle around the second area shows P2 in its new
location.
<!-- PDF page 57 -->

Table 19-3   Example: Drawing Equal-Size Pictures on a Page
<Esc>E                      Reset the printer.
<Esc>&l1O                   Select landscape orientation.
<Esc>%0B                    Enter HP-GL/2 mode, using the
default picture frame size and anchor
point.

IN;                         Initialize HP-GL/2 mode.

IP500,500,5450,7500;        Set P1 to be (500,500) and P2 to be
(5450,7500).

SC0,10,0,15;                Set up user-unit scaling to range from
(0,0) to (10,15).
SP1;                        Select pen number 1. Even though
there is no physical pen, the SP
command must be used to enable
printing.

PA0,0;                      Begin absolute plotting from the
origin (0,0).

PD10,0,10,15,0,15,0,0;PU;   Pen Down and print from (0,0) to
(10,0) to (10,15) to (0,15) to (0,0);
then Pen Up.

IP5550,500                  Input a new P1 and allow P2 to
automatically track it.

PA0,0;                      Begin absolute plotting from the new
origin.

PD10,0,10,15,0,15,0,0;PU;   Pen Down and print from (0,0) to
(10,0) to (10,15) to (0,15) to (0,0);
then Pen Up.
<Esc>%0A                    Enter PCL Mode.
<Esc>E                      Reset the printer to complete the job
and eject the page.
<!-- PDF page 58 -->

Figure 19-5 Drawing equal-size pictures on a page

Note          The P1/P2 frames are not windows or graphics limits; the pen can
print HP-GL/2 images anywhere within the PCL Picture Frame. Note
that the new P1 and P2 retain their scaled values. This allows you to
use the same coordinates on both halves of the page. In contrast, if
you do not assign a scale to P1 and P2, you must calculate the new
plotter unit coordinates for the drawing on the second half of the page.

### Creating Mirror-Images

For most drawings, you will probably set P1 and P2 so that P1 is in
the lower-left corner and P2 is in the upper-right corner of the scaling
area. However, you can change the relationship of P1 and P2 to
produce a mirror-image effect.

You can “mirror-image” any scaled drawing (those drawings using
the SC command) by changing the relative locations of P1 and P2,
or changing the coordinate system by using SC. You can mirror-
image labels using the Absolute Direction and Relative Direction
(DI and DR) commands, the Relative Character Size (SR) command,
or using the Absolute Character Size (SI) command. (The DI, DR,
and SR commands are discussed in Chapter 23, The Character
Group.)
<!-- PDF page 59 -->

The following example uses a subroutine to draw the same picture
(an arrow) four times. Because the program changes the relative
locations of P1 and P2, the direction of the arrow is different in each
of the four drawings. The

program sets P1 and P2, draws the plot, then returns to reset P1
and P2 (using the IP command). This continues until all four possible
mirror-images are plotted. (The original drawing is shown in each
picture so you can compare the orientation of the mirror-image.)

Table 19-4    Example: Creating a Mirror-Image
<Esc>E                        Reset the printer.
<Esc>%0B                      Enter HP-GL/2 mode.

IN;                           Initialize HP-GL/2 mode.

SP1;                          Select pen number 1. You must use
the SP command to enable printing.

IP1500,3600,3000,5100;        Specify the P1/P2 locations for the first
arrow figure.

SC-15,15,-10,10;              Set up user scaling: (-15,-10) to
(15,10).

(Run subroutine)              Run the subroutine (below) that prints
the arrow image.

IP3000,3600,1500,5100;        Change the physical locations of P1
and P2 to flip the image to the left.

(Run subroutine)              Print the second image.

IP1500,5100,3000,3600;        Change the physical locations of P1
and P2 to flip the image down.

(Run subroutine)              Print the third image.

IP3000,5100,1500,3600;        Change P1/P2 locations to flip the
image to the left and down.

(Run subroutine)              Print the fourth image.
<Esc>%0A                      Enter the PCL mode.
<Esc>E                        Send a reset to end the job and eject
the page.
<!-- PDF page 60 -->

Table 19-4   Example: Creating a Mirror-Image (continued)

 SUBROUTINE:                 Subroutine that prints the arrow figure
                             on the next page
 PA1,2;PD1,4,3,4,3,7,2,7,
 4,9,6,7,5,7,5,4,12,4,12,
 5,14,3,12,1,12,2,1,2; PU;

Figure 19-6 Creating a mirror-image
<!-- PDF page 61 -->

Adapting the HP-GL/2 Coordinate System to
Match the PCL System
The following example uses the IP and SC commands to change
HP-GL/2 coordinate system to match the default PCL coordinate
system. The IP command is used to invert the Y-axis so that the Y
values increase as the pen moves down the page. The SC command
equates user-units to dot positions (300 dots-per-inch). The example
draws a few lines in both PCL and HP-GL/2 modes to demonstrate
that the coordinate systems are lined up correctly (the end points of
the lines intersect).

Notes   Sending an IN (Initialize) or DF (Default) command causes the
coordinate system to revert to the HP-GL/2 default.

Since this example is based on the default top margin and text length,
changing the top margin or the text length moves the two coordinate
systems out of alignment.

Table 19-5    Example: Adapting the HP-GL/2 Coordinate System
                to Match the PCL System in Portrait Orientation
<Esc>E                      Reset the printer.
<Esc>&l2A                   Set the page size to letter.
<Esc>&l0O                   Specify portrait orientation.
<Esc>&l0E                   Set top margin to 0.
<Esc>*p0x0Y                 Move to position (0,0).
<Esc>*c5760x7920Y           Set picture frame to 8’’ x 11’’ (size of
                            logical page).
<Esc>*c0T                   Set picture frame anchor point to
                            current PCL cursor position (0,0).
<Esc>%1B                    Enter HP-GL/2 mode with the HP-GL/2
                            cursor or pen at the PCL cursor
                            position.
<!-- PDF page 62 -->

Table 19-5    Example: Adapting the HP-GL/2 Coordinate System
                to Match the PCL System in Portrait Orientation

 IN;SP1;                     Initialize HP-GL/2 command values and
                             select pen number 1 (black). (The IN
                             command moves the pen position from
                             the anchor point to the HP-GL/2 origin,
                             the lower-left corner of the PCL Picture
                             Frame.)

 SC0,3.3867,0,-3.3867,2      Set-up a user scale with a user-unit
                             equal to 1/300 inch. Scale command
                             type 2, the scale is the ratio of plotter
                             units/user-units (1016 plotter
                             units-per-inch/300 dots-per-inch =
                             3.3867). The minus 2 Y-value changes
                             the HP-GL/2 Y direction to match that of
                             the PCL coordinate system.

 IR0,100,0,100               Place P1 (point 0,0) at the top of the
                             PCL picture frame.

 PU0,0;                      Lift the pen and move to (0,0) (upper left
                             corner — since HP-GL/2 coordinate
                             system now matches PCL coordinate
                             system). Every subsequent pen move
                             can be specified using the same
                             coordinate numbers in either mode. The
                             following commands demonstrate that
                             the grids are synchronized.

 PU300,300;PD600,600;        Lift the pen and move it to (300,300);
                             then draw a line to (600,600). This
                             draws a line at a 45° angle down from
                             the starting point.
 <Esc>%1A                    Enter the PCL mode with HP-GL/2’s
                             pen position being inherited as PCL’s.
                             CAP=(600,600).
 <Esc>*c300a4b0P             Draw a horizontal line (rule) that is 300
                             PCL units wide by 4 PCL units. (Note
                             that the cursor position after a rule is
                             printed is at the beginning of the rule —
                             in this case, (600,600).)
<!-- PDF page 63 -->

Table 19-5   Example: Adapting the HP-GL/2 Coordinate System
 to Match the PCL System in Portrait Orientation
<Esc>%1BPU;PR300,0;         Enter HP-GL/2 mode (inheriting PCL’s
PD;PR0,500;              CAP) and lift the pen; move to a point
           300 user-units (dots) to the right; place
           the pen down and print a line 500
           user-units down.
<Esc>%1A                 Enter the PCL mode with the CAP at
           the current HP-GL/2 pen position.
<Esc>E                   Reset the printer to end the job and
           eject a page.

Figure 19-7 Adapting the HP-GL/2 coordinate system to match
the PCL system in portrait orientation
