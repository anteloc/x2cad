# Using Fonts

> PCL 5 Printer Language Technical Reference Manual, Part II, Chapter 23 "The Character Group"; PDF pages 259-261.

<!-- PDF page 259 -->

In HP-GL/2 mode, the printer uses three different types of fonts:

-  Scalable fonts — Characters can be displayed at any size.
    The characters are defined as a set of points on the outline of
    a character and corresponding mathematical relationships
    describing the interaction between these outline points. A
    scalable outline character can be resized (using SI and SR),
    rotated (using DI and DR), and distorted (using SL).
-  Bitmap fonts — Characters defined as an array of dots in a
    raster pattern. A bitmap character cannot be transformed
    using SI, SR, or SL, but they can be used with all of the other
    commands in this chapter (see the SB command). Bitmap
    characters are always placed in an orthogonal direction (to
    the PCL page) closest to the print direction established using
    the DI and DR commands (see Figure 23-17).
-  Stick and Arc fonts — Characters are drawn as a series of
    vectors. The characters are defined as a set of endpoints. You
    can resize (using SI or SR), rotate (using DI and DR), and distort
    (using SL) Stick fonts. Stick fonts are defined on a dimensionless
    grid. The main body of each character fits within a 32- by 32-unit
    box, with descenders extending beneath. The Stick font is
    fixed-spaced, and the Arc font is proportional.

Printing with Fixed-Spaced and Proportional
Fonts
Proportional fonts, by definition, use different amounts of horizontal
space for each letter. This variation produces some differences in the
definition of the character cell, and in the way some of the labeling
commands work with these fonts. These differences are described in
this section.
<!-- PDF page 260 -->

Figure 23-8 and Figure 23-9 show the difference between
fixed-spaced and proportional fonts.

Figure 23-8 Fixed-Spaced Font

With proportional fonts, the actual space occupied by each character
varies according to the character’s width (Figure 23-9).

Figure 23-9 Proportional Font
<!-- PDF page 261 -->

When printing proportional fonts, the Character Plot (CP) command
uses the width of the Space control code to determine horizontal
spaces and the Line Feed height for determining vertical spacing.
The Extra Space (ES) command uses the horizontal escapement
distance (a font metric) to compute horizontal spaces and the Line
Feed height for determining vertical spacing. Both of the character
size commands (SI and SR) use cap height and average character
width in calculating character size. Otherwise, these commands
behave the same as they do with fixed-spaced fonts.
