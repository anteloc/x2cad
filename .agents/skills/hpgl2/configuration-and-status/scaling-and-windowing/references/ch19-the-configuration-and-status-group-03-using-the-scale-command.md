# Using the Scale Command

> PCL 5 Printer Language Technical Reference Manual, Part II, Chapter 19 "The Configuration and Status Group"; PDF pages 50-53.

<!-- PDF page 50 -->

Scaling allows you to establish units of measure with which you
are familiar, or which are more logical to your drawing. The Scale
command (SC) determines the number of user-units along the X-
and Y-axes between P1 and P2. The actual size of the units depends
on the locations of P1 and P2 and the range of user-units set up by
the SC command.

There are three types of scaling:

-  Anisotropic
-  Isotropic
-  Point-factor
Anisotropic scaling indicates that the size of the units along the
X-axis may be different than the size of the units on the Y-axis.
Isotropic scaling, then, indicates that the units are the same size
on both axes. Point-factor scaling sets up a ratio of plotter units to
user-units.

The Scale command does not change the locations of P1 and P2,
only their coordinate values. Also, scaling is not limited to the
rectangular area defined by P1 and P2, but extends across the
entire printing area within the PCL Picture Frame.
<!-- PDF page 51 -->

       For example, to divide the X-axis into 12 units, and the Y-axis into
     10 units, specify the X-axis to scale from 0 to 12, and the Y-axis to
     scale from 0 to 10. P1 becomes the origin with user-unit coordinate
     (0,0) and P2 becomes (12,10). The entire plotting area is now divided
     into the desired units. Subsequent plotting commands use these units
     (see Figure 19-1). If you command the printer to move to the point
     (3,4), the printer moves to the location equivalent to (3,4) user-units
     (not (3,4) plotter units).

     Figure 19-1 User-Unit Scaling with Default P1 and P2

     If you move the locations of P1 and P2, the size of the user-units
     changes. Assume that the previous illustration showed P1 and P2
     in their default locations (the lower-left and upper-right corners,
     respectively, of the PCL Picture Frame). In Figure 19-2, P1 and P2
     have the same user-unit values (set with the Scale command [SC]),
     but their physical locations have been changed (using Input P1 and
     P2 [IP]). Note that the size of the user-units decreased.
<!-- PDF page 52 -->

Figure 19-2 Same User-Unit Scaling with New P1 and P2

To further illustrate the flexibility of user-unit scaling, Figure 19-3
shows the P1 and P2 locations with negative user-unit values.
Note that the framework set by the scaling points P1 and P2 is not
a graphics limit. The user-unit coordinate system extends across the
entire PCL Picture Frame area. You can print to a point beyond P1 or
P2 as long as you are within the PCL Picture Frame. In Figure 19-3,
P1 is in the -X and -Y quadrant.

Note          You can use coordinate points that are outside of the PCL Picture
Frame boundaries or even off of the page, but only that portion of the
vector graphics image that falls within the effective window is printed.
For example, you can draw a small portion of the circumference of a
circle with a 5-foot radius by moving the pen 5 feet from the page and
issuing a CI command (specifying a 5-foot radius); only the portion of
the arc that falls within the effective window is printed.
<!-- PDF page 53 -->

Figure 19-3 New P1 and P2 User-Unit Scaling with
Negative Values

Refer to the Scale (SC) command at the end of this chapter for more
information on scaling drawings.
