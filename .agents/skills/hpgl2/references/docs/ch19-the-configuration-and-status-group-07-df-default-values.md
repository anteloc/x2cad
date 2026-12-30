# DF, Default Values

> PCL 5 Printer Language Technical Reference Manual, Part II, Chapter 19 "The Configuration and Status Group"; PDF pages 65-67.

<!-- PDF page 65 -->

This command returns the printer’s HP-GL/2 settings to the factory
default settings. Use the Default Values (DF) command to return the
printer to a known state while maintaining the current locations of P1
and P2 (unlike the IN command). When you use DF at the beginning
of a command sequence, graphics parameters such as character
size, slant, or scaling are defaulted.

        DF [;]

The DF command resets the printer to the conditions listed in Table
19-7.

Table 19-7    Default Conditions

Function                     Command      Default Condition

Anchor Corner                AC           Anchor corner (not the
                                          same as the picture frame
                                          anchor point) set to
                                          lower-left corner of PCL
                                          Picture Frame, relative to
                                          the current coordinate
                                          system.

Alternate Font               AD           Stick Font (11.5-pt., 9-cpi,
Definition                                upright, medium)
Character Fill Mode          CF           Solid fill, no edging.
<!-- PDF page 66 -->

Table 19-7      Default Conditions (continued)

 Absolute Direction       DI1,0         Character direction parallel
                                        to X-axis.
 Define Label             DT            ETX and non-printing
 Terminator                             mode.

 Define Variable Text     DV            Text printed left to right
 Path                                   with normal Line Feed.

 Extra Space              ES            No extra space.

 Fill Type                FT            Solid fill.
 Input Window             IW            Set equal to PCL Picture
                                        Frame Window.

 Line Attributes          LA            Butt caps, mitered joins,
                                        and miter limit=5.

 Label Origin             LO1           Standard labeling starting
                                        at current location.
 Line Type                LT            Solid line, relative mode,
                                        pattern length=4% of
                                        diagonal distance from P1
                                        to P2.

 Plotting Mode            PA            Absolute plotting.

 Polygon Mode             PM            Polygon buffer cleared.

 Raster Fill              RF            Solid black.

 Scalable or Bitmap       SB0           Scalable fonts only.
 Fonts

 Scale                    SC            User-unit scaling off.
 Screened Vectors         SV            No screening

 Standard Font            SD            Stick Font (11.5-pt., 9-cpi,
 Definition                             upright, medium)

 Absolute Character       SI            Turns off size
 Size                                   transformation.

 Character Slant          SL            No slant.

 Symbol Mode              SM            Turns off symbol mode.

 Select Standard Font     SS            Standard font selected.
<!-- PDF page 67 -->

Table 19-7         Default Conditions (continued)

 Transparency Mode           TR1            Transparency mode on.

 Transparent Data            TD             Normal printing mode.

 User-Defined Line           UL             Defaults all 8 line types.
 Type

In addition, the printer updates the Carriage Return point for labeling
to the current pen location. (See Chapter 23, The Character Group,
for more information on the Carriage Return point.)

The DF command does not affect the following HP-GL/2 conditions.

-    Locations of P1 and P2.
-    Current pen, its location, width, width unit selection, and up/down
-    position.
-    HP-GL/2 drawing rotation.

Table 19-8         Related commands

 Related Commands              Group

 IN, Initialize                The Configuration/Status Group
