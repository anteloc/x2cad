# Windowing: Setting Up Soft-Clip Limits

> PCL 5 Printer Language Technical Reference Manual, Part II, Chapter 19 "The Configuration and Status Group"; PDF pages 64-65.

<!-- PDF page 64 -->

Soft-clip limits temporarily restrict pen movement to a rectangular
area, or window. When you initialize or set the printer to default
conditions, the soft-clip limits are the same as the PCL Picture
Frame limits.

To create a window, you use the Input Window (IW) command.
The printer does not draw outside the window.

The following illustration shows the four types of line segments you
can specify from one point to another.

Table 19-6    The Four Types of Line Segments

   Type      From Last Point              To New Point

     1       Inside window area           Inside window area

     2       Inside window area           Outside window area

     3       Outside window area          Inside window area

     4       Outside window area          Outside window area

Figure 19-8 The four types of line segments
<!-- PDF page 65 -->

The IW command lets you control the size of the HP-GL/2 printing
area so that you can draw a particular portion of a drawing. You can
leave the rest as white space, or use the remaining area for labels, or
another drawing. Refer to “The Vector Graphic Limits” in Chapter 17,
and the IW command description later in this chapter.
