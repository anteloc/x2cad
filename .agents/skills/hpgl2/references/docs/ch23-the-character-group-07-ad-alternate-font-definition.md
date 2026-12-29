# AD, Alternate Font Definition

> PCL 5 Printer Language Technical Reference Manual, Part II, Chapter 23 "The Character Group"; PDF pages 262-264.

<!-- PDF page 262 -->

This command is similar to the Standard Font Definition (SD)
command that defines the primary HP-GL/2 font. In addition the
AD command defines an alternate HP-GL/2 font and its characteris-
tics: font spacing, pitch, height, posture, stroke weight, and typeface.
It allows the font characteristics to be assigned to the secondary
(alternate) font definition. Use AD to set up an alternate font that
you can easily access when labeling.

         AD kind,value...(,kind,value;)

or

         AD (;)

Parameter         Format          Functional Range               Default

kind              clamped         1 to 7                         no default
                  integer

value             clamped         kind dependent*                kind dependent*
                  real

* Refer to the table following the parameter descriptions.
The AD command allows you to define another font and its font
characteristics.

-   No Parameters — Defaults the alternate font characteristics to
     that of the Stick font (see the following table).
-   Kind — Specifies the characteristic for which you are setting a
     value (see the following table).

Table 23-6

Kind       Characteristic          Default Value             Description

1          Symbol Set              277                       Roman-8

2          Font Spacing            0                         fixed spacing

3          Pitch                   9                         characters per inch

4          Height                  11.5                      font point size

5          Posture                 upright                   upright
<!-- PDF page 263 -->

Table 23-6    (continued)

6         Stroke Weight     0                   medium
7         Typeface          48                  Stick (fixed vector)

-  Value — Defines the properties of the characteristic specified by
the kind parameter.

Note   When selecting fonts, the different characteristics (symbol set,
spacing, pitch, etc.) are prioritized as shown in the table above,
with symbol set being the highest priority and typeface being the
lowest. The font selection priority is the same for HP-GL/2 as for
PCL font selection. For more information about the priority of font
characteristics, see the “Font Selection by Characteristic” discussion
in Chapter 8.

Note   To avoid duplication of many pages of tables, the tables listing the
kind parameters (symbol set, spacing, typeface, etc.) are located
with the description of the SD (Standard Font Description) command.

The following example shows the command used to designate a
30-point CG Times Bold Italic font in the ASCII symbol set (use the
Select Alternate Font (SA) command to select this font after it is
designated):

Note that the pitch parameter is missing in the above command
because the designated font is proportionally spaced.

Table 23-7

Related Commands                    Group

FI, Select Primary Font             The Character Group
FN, Select Secondary Font

LB, Label
<!-- PDF page 264 -->

Table 23-7        (continued)

SA, Select Alternate Font
SB, Scalable or Bitmap Fonts

SD, Standard Font Definition

SI, Absolute Character Size

SR, Relative Character Size

SS, Select Standard Font

TD, Transparent Data
