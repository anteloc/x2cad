# PM, Polygon Mode Command

> PCL 5 Printer Language Technical Reference Manual, Part II, Chapter 21 "The Polygon Group"; PDF pages 178-182.

<!-- PDF page 178 -->

This command enters polygon mode for defining shapes, such as
block letters or any unique area, and exits for subsequent filling
and/or edging. Fill polygons using the Fill Polygon (FP) command
and/or outline them using the Edge Polygon (EP) command.

           PM polygon definition [;]

or

           PM [;]

    Parameter       Format             Functional Range   Default

    polygon         clamped            0, 1, and 2        0
    definition      integer

In polygon mode, you define the area of the polygon(s) using graphics
commands. These commands (and associated X,Y coordinates) are
stored in the polygon buffer. The polygon is not printed until you exit
polygon mode and fill and/or outline the area.

-     No Parameters — Clears the polygon buffer and enters polygon
       mode. Equivalent to (PM0).
-     Polygon Definition — Defines polygon mode status as follows.
       • 0 — Clears the polygon buffer and enters polygon mode.
       • 1 — Closes the current polygon (or subpolygon) and remains
         in polygon mode; all commands sent following PM1 but before
         a PM2 (or the next PM1) are stored as one subpolygon.
       • 2 — Closes current polygon (or subpolygon) and exits polygon
         mode.
The following paragraphs explain how to use each parameter. The
order in which you use these commands is very important.

### (PM0) or (PM)

Use (PM0) to clear the polygon buffer and enter polygon mode. While
in polygon mode, only certain commands are allowed. The following
list contains these commands:
<!-- PDF page 179 -->

       Table 21-19

       Polygon Mode
       Allowable Commands                   Group

       DF, Default Values                   The Configuration/Status Group
       IN, Initialize

       AA, Arc Absolute                     The Vector Group

       AR, Arc Relative

       AT, Absolute Arc Three Point

       BR, Bezier Relative

       BZ, Bezier Absolute

       CI, Circle

       PA, Plot Absolute

       PD, Pen Down

       PE, Polyline Encoded

       PR, Plot Relative

       PU, Pen Up

       RT, Relative Arc Three Point
       PM1/PM2, Polygon Mode                The Polygon Group

       The polygon buffer stores the lines (vectors) that define your polygon.
       These vectors are accessed later when you exit polygon mode and fill
       and/or edge the polygon.

Note   While in polygon mode, the CI command is interpreted differently
       than other graphics commands. Refer to “Drawing Circles in Polygon
       Mode,” earlier in this chapter for more details.

       When you define a polygon, the pen location before the PM0
       command is the first point (vertex) of the polygon, and the first point
       stored in the polygon buffer. For example, if you execute the
<!-- PDF page 180 -->

commands (PA0,1750;PM0), the absolute coordinates (0,1750)
specify the first point of your polygon. Each subsequent pair of
coordinates defines a point, or vertex, of the polygon.

You can define points with the pen up or down. However, the EP
command only draws between points that are defined when the
pen is down. On the other hand, the FP command fills the area(s)
between all vertices, regardless of whether the pen is up or down
when defined.

It is good programming practice to ‘close’ the polygon before exiting
polygon mode. Closing a polygon means adding the final vertex that
defines a continuous shape; the last coordinates or increments
represent the same location as the

first. If you have not closed the polygon, executing (PM1) or (PM2)
forces closure by adding a point to close the polygon.

You can also use the Initialize (IN) or Default Values (DF) commands
while in polygon mode. Both commands exit polygon mode, clear
the polygon buffer, and begin executing subsequent commands
immediately. You must exit polygon mode to execute other HP-GL/2
graphics commands.

Note         Sending an <Esc>E while in polygon mode causes the printer to exit
polygon mode, clear the polygon buffer, exit HP-GL/2 mode, and
eject a page. Sending an <Esc>E while in polygon mode is not recom-
mended, but it performs an important function (allowing you to
recover from a previous job that left the printer in polygon mode).

### (PM1)

Use (PM1) to close the current polygon (or subpolygon) and remain
in polygon mode; the printer adds a closure point if necessary. When
you use (PM1), the point after (PM1) becomes the first point of the
next subpolygon. This move is not used as a boundary when filling a
polygon with FP. When drawing the polygon, the pen always moves
to this point in the up position, regardless of the current pen status.
Each subsequent coordinate pair after (PM1) defines a point of the
subpolygon.
<!-- PDF page 181 -->

### (PM2)

Use (PM2) to close the current polygon (or subpolygon) and exit
polygon mode. Remember, if you have not closed your polygon,
executing (PM2) adds a point to close the polygon. Refer to “Pen
Status and Location” in Chapter 17, Introduction to HP-GL/2
Graphics.

The following example draws the surface area of a 3-prong electrical
receptacle as a series of subpolygons, then fills and edges it using
the FP and EP commands, respectively.

Table 21-20 Example: Using the PM Command

<Esc>E                     Reset the printer.

<Esc>%0B                   Enter HP-GL/2 mode.

IN;                    Initialize HP-GL/2 mode.

SP1;                   Select pen number 1. Even though there is
no physical pen, the SP command must be
used to enable printing.

PA2000,2000;           Specify absolute plotting and move to
(2000,2000).

PM0;PD3000,2000,       Enter polygon mode, store a Pen Down
3000,3000;             command, and store locations (3000,2000)
and (3000,3000).

PD2000,3000,           Store two more pen-down locations,
2000,2000;             (2000,3000) and (2000,2000).

PM1;                   Close the first polygon.

PD2080,2160,2480,      Store 5 pen-down locations for a
2160, 2480,2340,       subpolygon.
2080,2340,2080,
2160;

PM1;                   Close the subpolygon.

PD2080,2660,2480,      Store pen-down locations for another
2660,2480,2840,        subpolygon.
2080,2840,2080,
2660;

PM1;                   Close the second subpolygon.
<!-- PDF page 182 -->

Table 21-20 Example: Using the PM Command (continued)

 PD2920,2340,2920,   Begin a third subpolygon that draws the
 2660,2720,2660;     ground plug portion of the receptacle.

 AA2720,2500,180;    Store a 180° arc that goes from (2720,2660)
 PD2920,2340;        to (2720,2500).

 PM2;FP;EP;          Close the subpolygon and exit polygon
                     mode. Fill (even/odd), then edge the polygon
                     and subpolygons currently stored in the
                     buffer.

 <Esc>%0A                Enter the PCL mode.

 <Esc>E                  Send a reset to end the job and eject the
                     page.

Figure 21-21

Table 21-21

 Related Commands                Group

 EP, Edge Polygon               The Polygon Group

 FP, Fill Polygon
