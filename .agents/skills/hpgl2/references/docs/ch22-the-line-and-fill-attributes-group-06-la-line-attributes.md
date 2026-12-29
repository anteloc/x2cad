# LA, Line Attributes

> PCL 5 Printer Language Technical Reference Manual, Part II, Chapter 22 "The Line and Fill Attributes Group"; PDF pages 211-217.

<!-- PDF page 211 -->

Specifies how line ends and line joins are physically shaped. Use this
command when drawing lines thicker than 0.35 mm.

         LA kind,value[,kind,value[,kind,value;]]

or

         LA [;]

 Parameter        Format             Functional Range      Default

 kind             clamped integer    1 through 3           1
 value            clamped integer    Kind 1: 1 - 4         1 (Butt)

                  clamped integer    Kind 2: 1 - 6         1 (Mitered)

                  clamped real       Kind 3: 1 to 32,767   5
<!-- PDF page 212 -->

There are three line attributes: line ends, line joins, and the miter limit.
The LA command parameters are used in pairs: the first parameter,
kind, selects a line attribute, and the second parameter, value,
defines the appearance of that attribute. The printer uses the
current line attributes when the optional parameter pairs are omitted.

-  No Parameters — Defaults the line attributes to butt ends,
    mitered joins, and a miter limit of 5. Equivalent to (LA1,1,2,1,3,5).
-  Kind— Specifies the line attribute for which you are setting a
    value. Attributes and kind parameter values are listed in the
    following table.
-  Value— Defines the characteristics of the attribute specified by
    the kind parameter. The available values are listed in the following
    table and described under each attribute.

Table 22-8

 Attribute        Kind     Value      Description

 Line Ends*          1         1      Butt (default)

                               2      Square
                               3      Triangular

                               4      Round

 Line Joins*         2         1      Mitered (default)
                               2      Mitered/beveled

                               3      Triangular

                               4      Round

                               5      Beveled

                               6      No join applied

 Miter Limit        3         **      5 (default, refer to description
                                      under Miter Limit)

* Lines with a width of 0.35 mm or less always have butt caps and no
join, regardless of the current attribute setting.

** Full range is 1 to 32,767, but values less than 1 are automatically
set to 1.
<!-- PDF page 213 -->

Note   Labels are always drawn with rounded ends and joins.

       Line Ends
       The value you specify for line ends determines how the ends of line
       segments are shaped. The following illustration describes the four
       types of line ends.

       Figure 22-11Four Line Ends

       Line Joins
       The value you specify for the line joins attribute determines how
       connecting line ends (corners) are shaped. The following illustration
       describes the five types of line joins. If the first and last points of a
       series of lines are the same, they join according to the current line
       join and miter limit.
<!-- PDF page 214 -->

Figure 22-12Five Line Joins

When you select ‘no join’ (LA2,6;), the currently selected line ends for
the two lines merely overlap. Refer to the following illustration.

Figure 22-13Overlapping Line Ends without Line Join Selection
<!-- PDF page 215 -->

     Miter Limit
     The value you specify for miter limit determines the maximum ‘length’
     of a mitered join, as shown in the following illustration. The miter limit
     is the ratio of the miter length (the length of the diagonal line through
     the join of two connecting lines), to the line width. For example, with
     the default miter limit of 5, the miter length can be as long as 5 times
     the line width.

     Figure 22-14Miter Limit

     When the miter length exceeds the miter limit, the point of the miter is
     clipped to the miter limit (the clipped miter is equivalent to a beveled
     join). The default miter limit is usually sufficient to prevent clipping
     except at very narrow join angles.

     Figure 22-15Miter Limit Clipping

     An LA command remains in effect until another LA command is
     executed, or the printer is initialized or set to default conditions.
<!-- PDF page 216 -->

The following example draws an electrical ground symbol using the
LA command.

Table 22-9   Example: Using the LA Command

 <Esc>E                Reset the printer.

 <Esc>%0B              Enter HP-GL/2 mode.

 IN;               Initialize HP-GL/2 mode.

 SP1;              Select pen number 1. Even though there is no
                   physical pen, the SP command must be used to
                   enable printing.

 PA4000,3000;      Specify absolute plotting and move the pen to
                   (4000,3000).

 PW2;LA1,3;        Set the pen width to 2 mm; specify a triangular
 PD3500,2500,      line end, place the pen down, and draw from the
 4000,2000;        current location to (3500,2500), then to
                   (4000,2000).
 PU3500,2500;      Lift the pen and move to (3500,2500); set the
 LA2,2,3,20;       line join to mitered/beveled and the miter limit to
 PD3000,2500,      20; set the pen down and draw a line to
 3000,2300;        (3000,2500), then to (3000,2300).

 PU2500,2300;      Lift the pen and move it to (2500,2300); specify
 LA1,4;            round line ends and draw a line to (3500,2300).
 PD3500,2300;

 PU2700,2100;      Lift the pen and move to (2700,2100), then set
 PD3300,2100;      the pen down and draw a line to (3300,2100).
 PU2900,1900;      Lift the pen and move to (2900,1900), then draw
 PD3100,1900;      a line to (3100,1900).

 <Esc>%0A              Enter the PCL mode.

 <Esc>E                Send a reset to end the job and eject the page.
<!-- PDF page 217 -->

     Figure 22-16

     Table 22-10

     Related Commands               Group

     FT, Fill Type                  The Line and Fill Attributes Group

     LT, Line Type
     PW, Pen Width

     UL, User-Defined Line Type

     AA, Arc Absolute               The Vector Group

     AR, Arc Relative

     AT, Absolute Arc Three Point

     BR, Bezier Relative
     BZ, Bezier Absolute

     CI, Circle

     RT, Relative Arc Three Point

     EA, Edge Rectangle Absolute    The Polygon Group

     EP, Edge Polygon

     ER, Edge Rectangle Relative
     EW, Edge Wedge

     FP, Fill Polygon

     RA, Fill Rectangle Absolute
     RR, Fill Rectangle Relative

     WG, Fill Wedge
