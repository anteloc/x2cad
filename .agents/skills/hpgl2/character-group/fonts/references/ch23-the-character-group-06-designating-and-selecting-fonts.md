# Designating and Selecting Fonts

> PCL 5 Printer Language Technical Reference Manual, Part II, Chapter 23 "The Character Group"; PDF pages 261-261.

<!-- PDF page 261 -->

If you intend to label with the default fixed-spaced font (Stick), you do
not need to use the SD or AD commands for designating standard
and alternate fonts. However, if you intend to use a different font (for
example, to match accompanying PCL text), you must use the SD or
AD commands to designate fonts before you can select those fonts
for labeling (using either SA or SS).

### Standard and Alternate Fonts

The following outlines some of the principles to use when labeling
with different fonts:

-  Designate the standard and alternate fonts using the SD and/or
    AD commands before labeling. If you are using the Stick font
    (the default) as your standard font, you need specify only your
    alternate font.
-  Select either the standard or alternate font, using either the SS or
    SA command before labeling.
    • Note that labeling always begins with the standard font, unless
      you use the SA command before you begin your label (or finish
      the previous label in the alternate font).
-  Switch from the standard font to the alternate font, either using
    SS and SA or the Shift In/Shift Out method. If you are changing
    fonts within a text string, the Shift In/Shift Out method is usually
    more efficient. Switch from the standard font to the alternate font
    using the ASCII Shift Out control character (SO, decimal code
    14). Switch from the alternate font to the standard font using the
    ASCII Shift In control character (SI, decimal code 15). (Note that
    a Shift In or Shift Out outside of the label command string is
    ignored.)
