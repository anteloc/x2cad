# TR, Transparency Mode

> PCL 5 Printer Language Technical Reference Manual, Part II, Chapter 22 "The Line and Fill Attributes Group"; PDF pages 238-239.

<!-- PDF page 238 -->

This command defines how the white areas of the source graphics
image affect the destination graphics image.

           TR [n][;]

or

           TR [;]

    Parameter       Format             Functional Range        Default

    n               clamped integer    0 or 1                  1 (on)

-      No Parameters— Defaults to transparency mode = on (TR1;).
-      n— Specifies whether transparency mode is on or off:
-      0— Transparency mode = off.
-      1— Transparency mode = on (default).
When transparency mode is on (default), the portion of a source
image which is defined by white pixels does not affect the destination;
whatever was already written to the page “shows through” the white
areas in the new image.

Figure 22-22Transparency Mode = ON
<!-- PDF page 239 -->

       When transparency mode is off, all source pixels are written to the
       destination, obscuring any underlying images.

       Figure 22-23Transparency Mode = OFF

       The transparency mode is defaulted by the <Esc>E Reset, IN, or DF
       commands.

Note   For more information on the transparency mode, see the discussion
       of the “Source Transparency Mode” in Chapter 13, The PCL Print
       Model.
