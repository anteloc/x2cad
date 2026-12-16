# LT, Line Type

> PCL 5 Printer Language Technical Reference Manual, Part II, Chapter 22 "The Line and Fill Attributes Group"; PDF pages 218-224.

<!-- PDF page 218 -->

This command specifies the line pattern to be used when drawing
lines. Use LT to vary lines and enhance your plot. Note that the ends
of dashed line segments in a line pattern are affected by current line
attributes (refer to the LA command earlier in this chapter).

         LT line type[,pattern length[,mode;]]

or

         LT [;]

or

         LT99 [;]

                                      Functional
 Parameter          Format            Range      Default

 line type          clamped integer   -8 to 8    solid line

                                      99         restores previous
                                                 line type

 pattern length clamped real          >0         4% of the distance
                                                 between P1 and P2

 mode               clamped integer   0 or 1     0 (relative)

The LT command applies to lines drawn by the AA, AR, AT, CI, EA,
EP, ER, EW, FP, PA, PD, PE, PR, RA, RR, RT, and WG commands.
Line types are drawn using the current line attributes set by the Line
Attribute (LA) command. For example, if you have used LA to specify
rounded ends, the printer draws each dash in a dashed line pattern
with rounded ends.

-   No Parameters- Defaults the line type to solid and saves the
     previous line type, pattern length, and any unused portion of
     the pattern (residue).
-   Line Type- Subsequent lines are drawn with the corresponding
     line pattern. Line patterns can be of fixed or adaptive type.
<!-- PDF page 219 -->

-  Positive line types (1 - 8) are fixed line types and use the
specified pattern length to draw lines. Any unused part of the
pattern (the residue) is carried over into the next line. The residue
is saved when any of the following commands are received: CI,
EA, EP, ER, EW, FP, PM, RA, RR, or WG. The residue is restored
when the current pen position is restored upon completion of
these HP-GL/2 commands.
-  The following commands clear current residue and vector end
points:

Table 22-11 Commands that Affect LT1 - LT8

Command                              Group

AC,Anchor Corner                     The Line and Fill

LA,Line Attributes                   Attributes Group

LT,Line Type

(except (LT) and (LT99) )

PW,Pen Width

RF,Raster Fill Definition

SP,Select Pen

TR,Transparency Mode

UL,User-Defined Line Type

WU,Pen Width Unit Selection

DF,Default Values                    The Configuration

IN,Initialize                        and Status Group

IP,Input P1 and P2

IR,Input Relative P1 and P2

IW,Input Window

RO,Rotate Coordinate System

SC,Scale
<!-- PDF page 220 -->

A zero line type (0) draws only a dot at the X,Y coordinates for AA,
AR, AT, CI, PA, PD, PR, and RT commands. Zero pen down values
and zero length lines also produce dots. A dot is a one plotter unit
long vector, drawn using the current line end and pen width. (Dots
within lines are drawn at the correct angle, but zero length vectors
are drawn along the user’s current X-axis.)

Negative line types (-1 - -8) are adaptive line types. The pattern
length is automatically adjusted so that each line contains one or
more complete patterns.

Line patterns are composed of alternate pen down and pen up
moves which are percentages of the pattern length (the first
percentage is always pen down).

99 (LT99) restores the previous line type (and residue if it is a
fixed-line type).

Note           If a solid line type is selected (LT;) when the LT99 command is issued,
and the current pen position has not changed, the previously selected
line type can be invoked using LT99. LT99 is ignored when a
non-solid line type is in effect, or if the pen is in a different position
than when the previous non-solid line ended. An example using this
command is to print a line in a non-solid line type, followed by a
rectangle in solid black; beginning at the end point of the previous
line, use LT99 to print another line in the previous non-solid line type.

Sending any of the following commands while plotting with a solid line
type clears the previous line type and a subsequent (LT99) has no
effect:

Table 22-12 Commands that Affect LT99

 Command                             Group

 AC,Anchor Corner                    The Line and Fill

 LA,Line Attributes                  Attributes Group
 LT,Line Type

 (except (LT) and (LT99) )

 PW,Pen Width
 RF,Raster Fill Definition
<!-- PDF page 221 -->

       Table 22-12 Commands that Affect LT99 (continued)

       SP,Select Pen
       TR,Transparency Mode

       UL,User-Defined Line Type

       WU,Pen Width Unit Selection

       DF,Default Values                   The Configuration

       IN,Initialize                       and Status Group

       IP,Input P1 and P2

       IR,Input Relative P1 and P2

       IW,Input Window

       RO,Rotate Coordinate System

       SC,Scale

       Figure 22-17 first shows the line type patterns, then gives the pattern
       percentages.

Note   Do not use an adaptive line type when drawing circles, arcs, wedges,
       or polygons. The printer attempts to draw the complete pattern in
       every chord (there are 72 chords in a circle using the default chord
       angle).
<!-- PDF page 222 -->

Figure 22-17Line Type Patterns and Pattern Percentages

> Transcription of Figure 22-17 (read from the page image, PDF page 222). Each pattern is a list of percentages of one
> pattern length, alternating pen down, pen up, pen down, ... (the first is always pen down; 0 draws a dot).
>
> | Line type | Kind | Pattern percentages (down, up, down, ...) |
> |---|---|---|
> | no parameter | default | solid line |
> | 8 | fixed | 50 10 0 10 10 10 0 10 |
> | 7 | fixed | 70 10 0 10 0 10 |
> | 6 | fixed | 50 10 10 10 10 10 |
> | 5 | fixed | 70 10 10 10 |
> | 4 | fixed | 80 10 0 10 |
> | 3 | fixed | 70 30 |
> | 2 | fixed | 50 50 |
> | 1 | fixed | 0 100 (a dot at the start of the pattern) |
> | 0 | | dot only at each point specified |
> | -1 | adaptive | 0 100 0 |
> | -2 | adaptive | 25 50 25 |
> | -3 | adaptive | 35 30 35 |
> | -4 | adaptive | 40 10 0 10 40 |
> | -5 | adaptive | 35 10 10 10 35 |
> | -6 | adaptive | 25 10 10 10 10 10 25 |
> | -7 | adaptive | 35 10 0 10 0 10 35 |
> | -8 | adaptive | 25 10 0 10 10 10 0 10 25 |

-  Pattern Length- Specifies the length of one complete line
    pattern, either as a percentage of the diagonal distance between
    the scaling points P1 and P2 or in millimeters (see mode below).
    You must specify a length greater than zero or the printer ignores
    the command. If you do not specify a length, the printer uses the
    last value specified.
-  Mode- Specifies how the values of the pattern length parameter
    are interpreted. If you do not specify a mode, the printer uses
    the last value specified. Values other than 0 or 1 invalidate the
    command.
-  0 - Relative mode. Interprets the pattern length parameter as
    a percentage of the diagonal distance between P1 and P2.
-  When specified as a percentage, the pattern length changes
    along with changes in P1 and P2.
<!-- PDF page 223 -->

-  1 - Absolute mode. Interprets the pattern length parameter in
millimeters.
-  When specified in millimeters, fixed line-type patterns assume
the specified length, but adaptive line-type pattern lengths are
adjusted to fit an integral number of patterns per vector. (This is
true for relative mode and absolute mode.)
If you do not specify the pattern length and mode parameters, then
the printer uses their current values. When using relative mode and
isotropic scaling, the pattern length changes with changes to
Xmin,Ymin and Xmax,Ymax.

An LT command remains in effect until another LT command is
executed or the printer is initialized or set to default conditions.

Figure 22-18Fixed and Adaptive Line Types

Table 22-13

Related Commands                      Group

FT,Fill Type                          The Line and Fill
PW,Pen Width                          Attributes Group

UL,User-Defined Line Type
<!-- PDF page 224 -->

Table 22-13

 AA,Arc Absolute               The Vector Group
 AR,Arc Relative

 AT,Absolute Arc Three Point

 CI,Circle

 PA,Plot Absolute

 PD,Pen Down

 PE,Polyline Encoded

 PR,Plot Relative

 RT,Relative Arc Three Point

 EA,Edge Rectangle Absolute    The Polygon Group

 EP,Edge Polygon

 ER,Edge Rectangle Relative

 EW,Edge Wedge

 FP,Fill Polygon

 RA,Fill Rectangle Absolute

 RR,Fill Rectangle Relative

 WG,Fill Wedge
