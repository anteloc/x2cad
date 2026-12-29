# The Vector Group: overview

> PCL 5 Printer Language Technical Reference Manual, Part II, Chapter 20 "The Vector Group" (opening pages); PDF pages 93-94.

<!-- PDF page 93 -->

20   The Vector Group

Introduction
The information in this chapter enables you to achieve the
following results in your programs:

-  Use absolute and relative coordinates when plotting.
-  Draw lines, arcs, bezier curves, and circles.
-  Encode coordinates to increase your printer’s throughput.
The following commands are described in this chapter.

Table 20-1   The Vector Group Commands

Command                           Summary

AA, Arc Absolute                  Draws an arc using absolute
coordinates.

AR, Arc Relative                  Draws an arc using relative
coordinates.

AT, Absolute Arc Three Point      Draws an arc from the current
pen location through two
absolute points.

BR, Bezier Relative               Draws a bezier curve using
relative coordinates as control
points.

BZ, Bezier Absolute               Draws a bezier curve using
absolute coordinates as
control points.
CI, Circle                        Draws a circle with a specified
radius.
<!-- PDF page 94 -->

Table 20-1   The Vector Group Commands (continued)

PA, Plot Absolute                Enables movement to
                                 absolute coordinate locations
                                 (with respect to the origin
                                 [0,0]).
PD, Pen Down                     Lowers the "pen" to the page.

PE, Polyline Encoded             Increases throughput by
                                 encrypting common HP-GL/2
                                 commands.

PR, Plot Relative                Enables movement relative to
                                 the current pen location.

PU, Pen Up                       Lifts the pen from the page.
RT, Relative Arc Three Point     Draws an arc from the current
                                 pen location through two
                                 relative points.
