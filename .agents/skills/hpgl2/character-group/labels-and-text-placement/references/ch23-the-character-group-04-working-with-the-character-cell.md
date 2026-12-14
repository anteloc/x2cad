# Working with the Character Cell

> PCL 5 Printer Language Technical Reference Manual, Part II, Chapter 23 "The Character Group"; PDF pages 256-258.

<!-- PDF page 256 -->

In each font, the basis for each character or space is the character
cell. Think of the character cell as a rectangular area around a
character that includes blank areas above and to the right of the
character. Refer to the Figure 23-5.

Figure 23-5 The Character Cell and HP-GL/2

Table 23-5

Term             Description

Baseline         The imaginary line on which a line of text rests. A
                 character’s descender (such as the bottom of a
                 lowercase “g”) extends below the baseline.

Linefeed         The distance from the baseline of a line of text to
                 the baseline of the next character line above or
                 below. For most fonts, the linefeed is about 1.2
                 times the point size (1.33 times the point size for
                 Stick fonts).
Point Size       Traditional character measure roughly equivalent to
                 the height of a capital letter M plus the depth of a
                 descender.
<!-- PDF page 257 -->

Table 23-5    (continued)

Cap Height        The distance from the baseline to the top of a
capital letter.

Character         The point at which the baseline meets the left edge
Origin            of the character cell.

Character         The lateral area allocated for character rendering.
Width

Character         The distance from the left edge of one character to
Plot (CP)         the beginning of the next character.
Cell Width

Character         A rectangular area with the height of a linefeed and
Plot (CP)         a width extending from the beginning of one
Cell              character to the beginning of the next.

The printer implements the following different types of fonts:

-  Scalable outline font
-  Bitmap font
-  HP-GL/2 Stick and Arc font
These are described in more detail in “Using Fonts” later in this
chapter. Figure 23-6 and Figure 23-7 show each type of font in
relation to its character cell.

Note   Proportional fonts do not actually have a fixed character “cell.” The
width occupied by each character depends on the character’s shape.

Figure 23-6 Scalable and Bitmap Character Cell
<!-- PDF page 258 -->

Figure 23-7 Stick Font Character Cell

When you use the SI (Absolute Character Size) or SR (Relative
Character Size) commands to change the size of the characters,
or use the ES (Extra Space) command to add extra space around
them, you alter the size of the CP (Character Plot) cell.

You can control almost all aspects of the label’s appearance: its
position, size, slant, spacing, and direction. This chapter explains
the commands that control these features. This chapter also tells
you how to select fonts other than the default font.
