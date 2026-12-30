# The HP-GL/2 Coordinate System

> PCL 5 Printer Language Technical Reference Manual, Part II, Chapter 17 "An Introduction to HP-GL/2 Vector Graphics"; PDF pages 17-18.

<!-- PDF page 17 -->

Both PCL and HP-GL/2 use a Cartesian Coordinate System. The
Cartesian coordinate system is a grid formed by two perpendicular
axes, usually called the X-axis and Y-axis (refer to Figure 17-4). The
intersection of the axes is called the origin of the system and has a
location of (0,0). The default HP-GL/2 coordinate system is different
than the PCL coordinate system; +Y is down in PCL and up in
HP-GL/2. In addition, the default origin is at the lower left in HP-GL/2
and at the upper left in PCL.

Note    The HP-GL/2 coordinate system can be set up to match the PCL
coordinate system. See the example entitled “Adapting the HP-GL/2
Coordinate System to Match the PCL System” in Chapter 19.

Figure 17-4 The HP-GL/2 Coordinate System

To locate any point on the grid (the printing area within the PCL
Picture Frame), move from the origin a number of units along the
X-axis, then move a number of units parallel to the Y-axis. The
number of units you move matches a coordinate location. Each
point is designated by the combination of its X-coordinate and
Y-coordinate, known as an X,Y coordinate pair. In , positive X
values are plotted to the right of the origin, and positive Y values
are plotted above the origin.
<!-- PDF page 18 -->

Study Figure 17-4 to locate these points: (0,0); (-2,2); (6,2); (6,3);
(10,0); (6,-3); (6,-2); (-2,-2); (0,0). Draw a straight line between each
point in the order listed. (You should have drawn an arrow.) This is a
simple demonstration of defining a vector image when in HP-GL/2
mode.

Note           To specify a point when programming an application, you must
always give a complete X,Y coordinate pair; the X coordinate is first
and the Y coordinate second. This manual shows coordinate pairs
in parentheses (X,Y) for clarity. Do not use parentheses in your
command sequence.

Using the default HP-GL/2 coordinate system, the origin is in the
lower left corner of the PCL Picture Frame, as shown in Figure 17-5.
Using the IP or IR commands, you can move the origin to other
locations. Then, using the SC command, you can define practically
any unit coordinate system. (This process is discussed in more
detail later in this chapter under “Scaling,” and also in Chapter 19.)

Figure 17-5 The Default HP-GL/2 Coordinate System
