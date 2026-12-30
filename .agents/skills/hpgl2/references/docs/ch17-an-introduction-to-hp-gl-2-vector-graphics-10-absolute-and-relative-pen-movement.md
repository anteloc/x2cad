# Absolute and Relative Pen Movement

> PCL 5 Printer Language Technical Reference Manual, Part II, Chapter 17 "An Introduction to HP-GL/2 Vector Graphics"; PDF pages 27-28.

<!-- PDF page 27 -->

The Plot Absolute (PA) and Plot Relative (PR) commands allow you to
set whether you want to draw using absolute or relative “pen” moves.
Absolute pen movement uses X,Y coordinates to specify an exact,
fixed point relative to the origin (0,0). In Figure 17-9, the coordinates
(3,8), (5,4), and (8,1) are always in the same place with respect to the
origin, no matter where the pen is when the coordinates are issued.

Figure 17-9 Absolute Coordinates

Relative pen movement uses X,Y increments to specify the number
of units the pen moves from its current pen location. All commands
that use relative increments include “relative” in their name (except
the PE command). (An example is the Edge Rectangle Relative
(ER) command.

In Figure 17-10 for example, assume that the pen is currently at the
origin (0,0). To move to the absolute points shown in Figure 17-9
using relative coordinates, count 3 units to the right and 8 units up
from the current pen location; these are both positive directions with
respect to the origin. This is the relative location (3,8). Now move 5
positive X-units and 7 negative Y-units from this location to the lower
point; this is the relative location (5,-7). From this location, move to
the last point by moving 3 negative X-units and 3 positive Y-units
(-3,3).
<!-- PDF page 28 -->

Figure 17-10Relative Coordinates

Relative movement is useful in many applications where you know
the dimensions of the shape you want, but do not want to calculate
the absolute coordinates. For example, if you want a box 4 X-units by
8 Y-units, you can use the Edge Rectangle Relative (ER) command to
draw the box without having to calculate the absolute coordinates of
the opposite corner. (The ER command draws a rectangle using the
current pen location as one corner, and the specified relative
coordinates as the opposite corner.)

Absolute pen movement is the default mode; coordinates received
within a PU (Pen Up) or PD (Pen Down) command are interpreted
as absolute plotter units unless a PR (Plot Relative) command
establishes relative mode. As with absolute coordinates, the relative
units can be either user-units or plotter units, depending on whether
the SC command is in effect.

Note           Relative increments add to the current pen location. The printer
automatically converts the new relative location to absolute
coordinates and updates the current pen location. Using relative
coordinates can be faster in cases where the I/O speed limits your
print speed, since relative coordinates are generally smaller
numbers and therefore transmit less data over the I/O.
