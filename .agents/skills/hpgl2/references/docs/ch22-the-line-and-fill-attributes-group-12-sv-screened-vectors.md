# SV, Screened Vectors

> PCL 5 Printer Language Technical Reference Manual, Part II, Chapter 22 "The Line and Fill Attributes Group"; PDF pages 235-237.

<!-- PDF page 235 -->

This command selects the type of screening (area fill) to be applied to
vectors. Options include lines, hatching patterns (fill types 3 and 4),
arcs, circles, edges of polygons, rectangles, wedges and PCL
user-defined patterns. SV does not affect solid fill types, stroked
characters, or edges of characters.

        SV [screen_type [,option1 [,option2]]][;]

or

        SV [;]

 Parameter        Format Functional Range Default

 screen_type      clamped 0, 1, 2, 21, 22           No screening (solid)
                  integer

 option1, option2 clamped type dependent*           type dependent
                  integer

* Refer to the table following the parameter descriptions.

There are four types of screen fill: shaded fill, HP-GL/2 user-defined
raster fill, predefined PCL cross-hatch patterns, and PCL
user-defined patterns.

-   No Parameters— Defaults to no screening (solid fill--same as
     SV0;).
<!-- PDF page 236 -->

-  screen_type— Selects the types of screening as follows:
    • 0— No screening
    • 1— Shaded fill
    • 2— HP-GL/2 User-defined raster fill (RF command)
    • 21— Predefined PCL cross-hatch patterns
    • 22— PCL user-defined raster fill (RF command)
    • Option1, Option2— The definition of these optional
      parameters depends on the screen type selected. The
      following table lists the options available for each fill type.

Table 22-21

 Screen/Type Description               Option1           Option2
       1        Shaded Fill            % Shading         Ignored
                                       (0 to 100)

       2        HP-GL/2                Pattern Index     0—Pen 1
                User-defined                             1—Current Pen
                Raster Fill

      21        PCL Cross-hatch        1-6               Ignored

      22        PCL User-defined       Pattern ID        Ignored
                Pattern Fill

For Type 1, specify the shading percentage using a number from 0 to
100. For example, to print vectors that are shaded 15%, specify
(SV1,15;).

For Type 2, option1 specifies the index number of the fill pattern
created using the RF (Raster Fill Definition) command. Option2
specifies whether the pattern should be printed in the color of pen
number 1 (option2 = 0 parameter) or the current pen (option2 = 1
parameter). The selected pen is applied to the 1’s pixels in the
raster pattern.

For Type 21, the option1 parameter selects one of the six predefined
PCL cross-hatch patterns using a value between 1 and 6. Refer to the
FT command for an illustration of the six different patterns and their
corresponding parameter numbers.
<!-- PDF page 237 -->

     For Type 22, the optional parameter selects the corresponding PCL
     user-defined pattern specified by way of the <Esc>*c#W command.
     Option1 specifies the pattern associated with the user-defined fill
     pattern. Option2 is ignored if present. See “User-Defined Pattern
     Graphics” in Chapter 13 for a discussion of PCL user-defined
     patterns.

     All parameters are optional. If all parameters are omitted, screening is
     turned off (the vectors are solid).

     If screen_type is present, but option1 and/or option2 are omitted,
     values previously specified for the specified screen_type are used.
     If none have been specified since the last power-on, IN, DF, or <Esc>E
     Reset, the defaults are assumed.

     All screening patterns use the current anchor corner (see the AC
     command description).

     Table 22-22

     Related Commands                  Group

     AC, Anchor Corner                 The Line and Fill Attributes Group

     FT, Fill Type

     PW, Pen Width

     RF, Raster Fill Definition

     WU, Pen Width Unit Selection

     Table 22-23 POSSIBLE ERROR CONDITIONS:

     Condition                    Printer Response

     1 or more parameters         ignores parameter
