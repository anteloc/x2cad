# Drawing Polygons

> PCL 5 Printer Language Technical Reference Manual, Part II, Chapter 21 "The Polygon Group"; PDF pages 154-160.

<!-- PDF page 154 -->

A polygon consists of one or more closed sequences of connected
line segments (which may cross each other). Drawing polygons
requires the use of the polygon mode. The Polygon Mode (PM)
command tells the printer to store subsequent commands and
coordinates in the polygon buffer before printing the shape.
(Rectangles and wedges are polygons which have their own
drawing commands; the printer automatically generates and
stores the coordinates in the polygon buffer.)

You can use the following commands in polygon mode to create
polygons. These commands are stored in the polygon buffer until
they are replaced with another polygon or the printer is initialized.

Table 21-7

 Polygon Definition Commands          Group
 AA, Arc Absolute                     The Vector Group

 AR, Arc Relative

 AT, Absolute Arc Three Point
 BR, Bezier Relative

 BZ, Bezier Absolute

 CI, Circle

 PA, Plot Absolute

 PD, Pen Down

 PE, Polyline Encoded
<!-- PDF page 155 -->

     Table 21-7    (continued)

     PR, Plot Relative
     PU, Pen Up

     RT, Relative Arc Three Point

     PM1/PM2, Polygon Mode               The Polygon Group

     Drawing Subpolygons
     While in polygon mode, you can define either one polygon or a series
     of subpolygons. Like a polygon, a subpolygon is a closed sequence
     of connected line segments. For example, the block letter C is one
     complete polygon. However, the block letter D is actually two
     subpolygons: the outline and the ‘hole.’

     Figure 21-7 Drawing Subpolygons

     To create one polygon, for example, the letter C, move the pen to the
     starting location for the polygon, then use the Polygon Mode (PM)
     command to enter polygon mode. Define the shape of the C using
     the appropriate commands and coordinates, then exit polygon mode.
     Now draw the polygon using either the Edge Polygon (EP) or Fill
     Polygon (FP) command.
<!-- PDF page 156 -->

To create a series of subpolygons, for example, the letter D, move the
pen to the starting location of the first subpolygon, then enter polygon
mode. Define the outer shape of the letter D using the appropriate
commands and coordinates, then close the subpolygon, staying in
polygon mode. Define the inner shape of the D, then exit polygon
mode. Now draw the subpolygons using either the Edge Polygon
(EP) or Fill Polygon (FP) command. For more information on entering
and exiting polygon mode, refer to the Polygon Mode (PM) command
discussed in this chapter.

In polygon mode, you can define points with the pen up or down.
However, the Edge Polygon (EP) command only draws between
points defined when the pen was down. In contrast, the Fill Polygon
(FP) command fills between all points, regardless of whether they
were defined when the pen was up or down. (Exception: the line
connecting two subpolygons is never drawn, and is not a fill
boundary.)

Filling Polygons
There are two methods which can be selected for filling polygons: the
even/odd fill method and the non-zero winding fill method.

Even/Odd Fill Method
There is a simple way to determine which portions of a single polygon
or series of subpolygons is filled when you send a Fill Polygon (FP)
command using the default method 0, (fill using even/odd rule):

Draw a straight line extending from any point within an enclosed area
of the polygon to a point outside the polygon. FP fills the enclosed
area in question only if the line you have drawn intersects the edges
of the polygon an odd number of times. Figure 21-8 illustrates this
‘odd-even’ rule.
<!-- PDF page 157 -->

Figure 21-8 Filling Polygons: Even/Odd Fill Method

Non-Zero Winding Fill Method
The non-zero winding fill algorithm (fill method 1) determines whether
a point is inside a region enclosed by a line path using the following
steps:

1   Draw a ray from the point across the path segment.

2   Add 1 every time the line segment crosses the ray from left to
right or bottom to top.

3   Subtract 1 every time the segment crosses the ray from right to
left or top to bottom.

4   FP fills the enclosed area in question if the sum of steps 2 and 3
is non-zero. Figure 21-9 illustrates the non-zero winding fill
concept.
<!-- PDF page 158 -->

Figure 21-9 Filling Polygons: Non-Zero Winding Fill Method

Drawing Circles in Polygon Mode
Polygon mode interprets the Circle (CI) command differently than the
other HP-GL/2 commands. The printer treats a circle as a complete
subpolygon. The printer automatically closes the first polygon (if any)
before starting the circle, and uses the first coordinates (if any) after
the circle is drawn to start a new subpolygon.

If you did not close your first polygon completely before sending the
CI command, the printer automatically closes the polygon by adding
a point (at the starting point of the previous subpolygon). This can
change your current pen location and the placement of the circle in
your polygon, resulting in an inaccurate polygon.

`Approximating Polygon Buffer Use

You can use the following formula to estimate how much buffer space
a polygon consumes. Each point in a polygon uses 8 bytes. For
example, the minimum number of points the printer will hold is 512.
<!-- PDF page 159 -->

     If you multiply 512 points by 8 bytes per point, the result is 4096 bytes
     (4 Kbytes). That means the minimum your printer can store in the
     polygon buffer is 4 Kbytes. That is the worst case, however. Unless
     the printer has a substantial amount of fonts, macros, or graphics
     already downloaded into user memory, you can put much more into
     the polygon buffer. As we just calculated, for every 4 Kbytes of extra
     unused user memory, the polygon buffer can store 512 more points.
     You can see how in most cases there is little chance of a polygon
     buffer overflow, especially with the addition of optional printer
     memory.

     The following formula explains how to calculate the buffer space used
     by a polygon:

     number of points in polygon × 8 = buffer space consumed by polygon''

     Counting the Points in a Polygon
     The starting pen location and each subsequent point define a
     polygon. As shown in the following illustration, a rectangle is
     defined by five points, not four. This is because the starting
     location is counted again as the ending location.

     Figure 21-10
<!-- PDF page 160 -->

The following shape has seven points.

Figure 21-11

Counting the Points in a Circle or Arc
When a circle or arc defines a polygon, the number of points depends
on the number of chords in the arc. There is always one more point
than the number of chords, because the starting location is counted
again as the ending location. Use the following formula to determine
the number of points used to draw a circle or arc:

Using this formula, a full circle with the default chord angle of 5°
consists of 73 points (360/5 + 1 = 73), and a 45° arc with a chord
angle of 3° consists of 16 points (45/3 + 1 = 16).

Notes        If the chord angle does not divide evenly into the arc, round up to the
next integer before adding one: 45/2 + 1 = 23 + 1 = 24.

In polygon mode, the smaller a circle’s chord angle, the more chords
will be stored in the polygon buffer to draw it.
