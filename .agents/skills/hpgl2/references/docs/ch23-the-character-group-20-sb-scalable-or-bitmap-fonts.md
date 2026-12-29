# SB, Scalable or Bitmap Fonts

> PCL 5 Printer Language Technical Reference Manual, Part II, Chapter 23 "The Character Group"; PDF pages 311-312.

<!-- PDF page 311 -->

This command specifies which types of fonts are used for labeling
commands. It allows you to restrict font selection to only scalable
fonts and the Stick and Arc fonts, disregarding bitmap fonts.

         SB [n;]

or

         SB [;]

Parameter         Format              Functional Range    Default

n                 clamped integer     0 or 1              0

This command is defaulted by the Default Values (DF) command. The
SB command takes effect immediately, changing both the standard
(primary) and alternate (secondary) fonts to be scalable only or
bitmap allowed, as requested.

-   No Parameter— Defaults to scalable fonts. Equivalent to SB0.
-   n— Determines the type of font according to the following
     parameter values:
     0— Scalable fonts only.

     1— Bitmap fonts allowed.

Note     When (SB1;) is active, all fonts obey the same restrictions as
bitmapped fonts regarding Character Fill, Orientation, Size, and Slant
(see table on next page).

Scalable fonts respond more accurately to some HP-GL/2
commands. The choice of scalable or bitmap fonts can affect the
performance of the following HP-GL/2 commands:
<!-- PDF page 312 -->

Table 23-38 AffectedCommands

 Command                       Limitation

CF                             Bitmapped characters cannot be edged.
DI,DR                          Bitmapped characters can be printed only
                               with orthogonal directions (0°, 90°, 180°,
                               or 270°).

SI,SR                          Sizes of bitmapped fonts are approximate
                               only.

SL                             The Slant command is ignored for
                               bitmapped fonts.

AD,SD,CP,LB

Note          The FI and FN commands implicitly change the value of SB. For
example, if SB = 0 and FI selects a bitmap font, SB is set to 1.
