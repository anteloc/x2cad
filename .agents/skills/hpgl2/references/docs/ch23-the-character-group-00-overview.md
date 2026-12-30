# The Character Group: overview

> PCL 5 Printer Language Technical Reference Manual, Part II, Chapter 23 "The Character Group" (opening pages); PDF pages 245-247.

<!-- PDF page 245 -->

23   The Character Group

Introduction
When you create an HP-GL/2 graphic and want to add text,
you can either enter PCL mode to add text to your image or
you can print text from within HP-GL/2 mode. If this is your first
experience with HP-GL/2, you should know that the term “label”
is used throughout this chapter to indicate the printing of text.
This chapter discusses the various ways you can “label” your
images using the printer’s vector graphics commands.

The information in this chapter enables you to perform the
following:

-  Position and print labels using any LaserJet font.
-  Change label size, slant, and direction.
-  Designate and select standard and alternate fonts.
-  Print with proportional- and fixed-spaced fonts.
-  Work with the character cell.
The following commands are described in this chapter:

Table 23-1    The Character Group Commands

Command                             Summary

AD, Alternate Font Definition       Specifies an alternate font for
labeling.

CF,Character Fill Mode              Specifies how outline fonts are
rendered.

CP,Character Plot                   Moves the pen the specified
number of character cells from
the current pen location.

DI,Absolute Direction               Specifies the slope of labels
independent of P1 and P2
locations.
<!-- PDF page 246 -->

Table 23-1   The Character Group Commands (continued)

DR,Relative Direction          Specifies the slope of labels
                               relative to P1 and P2 locations.
DT,Define Label Terminator     Defines the character or code
                               that ‘turns off’ labeling.

DV,Define Variable Text Path   Specifies the label path as
                               right, left, up, or down.

ES,Extra Space                 Increases or reduces space
                               between label characters and
                               lines.

FI,Select Primary Font         Selects as standard a font
                               previously assigned a PCL
                               font ID number.
FN,Select Secondary Font       Selects as alternate a font
                               previously assigned a PCL
                               font ID number.

LB, Label                      Prints text using the currently
                               selected font.

LO, Label Origin               Positions labels relative to the
                               current pen location.

SA, Select Alternate Font      Selects the font designated by
                               AD for labeling.

SB, Scalable or Bitmap Fonts   Specifies the type of fonts to
                               be used for labels.

SD, Standard Font Definition   Specifies the standard font for
                               labeling.
SI, Absolute Character Size    Specifies an absolute
                               character size (in centimeters).

SL, Character Slant            Specifies the slant at which
                               labels are printed.

SR, Relative Character Size    Specifies the size of
                               characters as a percentage
                               of the P1/P2 distance.
SS, Select Standard Font       Selects the font designated
                               by SD for labeling.
<!-- PDF page 247 -->

Table 23-1    The Character Group Commands (continued)

TD, Transparent Data              Specifies whether control
                                  characters perform their
                                  function or are printed as
                                  characters when printing text.
