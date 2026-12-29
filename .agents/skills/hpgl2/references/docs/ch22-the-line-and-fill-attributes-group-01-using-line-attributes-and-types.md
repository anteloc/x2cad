# Using Line Attributes and Types

> PCL 5 Printer Language Technical Reference Manual, Part II, Chapter 22 "The Line and Fill Attributes Group"; PDF pages 198-200.

<!-- PDF page 198 -->

You can change the appearance of the lines you draw by using the
Line Attribute (LA) and Line Type (LT) commands. The Line Attribute
command lets you specify whether the ends of lines and corners of
joined lines should appear as square, triangular, round, or beveled.

Figure 22-1 Line Ends Attribute

Line types are repeated patterns of dots and/or dashes (including
solid lines). The following shows some examples of line types. Note
that you can also vary the width of the lines and line types you draw
by using the Pen Width (PW) command.
<!-- PDF page 199 -->

     Figure 22-2 Line Types Attribute

     Once you specify a line type and line attributes, all lines created by
     the following commands are drawn using the new line type and
     attributes. Line types and their interactions with fill patterns are
     discussed later in this chapter.

     Table 22-2    Commands Affectedby Line Types

      Command                                  Group

     AA, Arc Absolute

     AR, Arc Relative

     AT, Absolute Arc Three Point

     BR,.Bezier Relative

     BZ,.Bezier Absolute

     PA, Plot Absolute                         The Vector Group

     PD, Pen Down

     PE, Polyline Encoded

     PR, Plot Relative

     RT, Relative Arc Three Point
     CI, Circle

     EA, Edge Rectangle Absolute

     EP, Edge Polygon

     ER, Edge Rectangle Relative               The Polygon Group
<!-- PDF page 200 -->

Table 22-2     Commands Affectedby Line Types (continued)

 EW, Edge Wedge

 FP, Fill Polygon

 RA, Fill Rectangle Absolute

 RR, Fill Rectangle Relative

 WG, Fill Wedge
