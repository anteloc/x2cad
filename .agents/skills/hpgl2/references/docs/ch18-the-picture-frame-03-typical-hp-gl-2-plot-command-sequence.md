# Typical HP-GL/2 Plot Command Sequence

> PCL 5 Printer Language Technical Reference Manual, Part II, Chapter 18 "The Picture Frame"; PDF pages 33-36.

<!-- PDF page 33 -->

Before we discuss the actual commands and how they operate, we
will demonstrate the general sequence in which these commands are
used to print HP-GL/2 files.

The following command sequence is usually followed when creating
HP-GL/2 images:

-  Send the job control and page control commands, and any
    other PCL commands that you wish to send before drawing the
    HP-GL/2 image. (See Chapters 3, 4, and 5 for job control and
    page control information.)
-  Specify the PCL Picture Frame dimensions using the <Esc>*c#X
    (Picture Frame Horizontal Size) and <Esc>*c#Y (Picture Frame
    Vertical Size) commands. These commands determine the
    boundary of the window in which you place or draw your image.
    The PCL Picture Frame represents the maximum boundary for
    your HP-GL/2 drawing.
-  Specify the picture frame anchor point using the <Esc>*c0T
    (Set Picture Frame Anchor Point) command. This command
    determines the position on the logical page where the upper
    left corner of the PCL Picture Frame is placed. Receipt of this
    command establishes the PCL picture frame anchor point at
    the PCL current cursor position.
-  If importing an existing plot, defined in absolute units, specify
    the HP-GL/2 plot size using the <Esc>*c#K (Horizontal HP-GL/2
    Plot Size) and <Esc>*c#L (Vertical HP-GL/2 Plot Size). This plot size
    represents the size of the original HP-GL/2 image. If you are
    creating a drawing within an application, do not send these
    commands.
-  Enter HP-GL/2 mode using the <Esc>%#B command.
-  Send HP-GL/2 commands (IN;SP1;. . .).
-  Exit HP-GL/2 mode by sending the <Esc>%#A (Enter PCL Mode)
    command.
-  Send more PCL commands if desired or issue an <Esc>E command
    to end the job and eject the page.

Note    Whenever a printer reset (<Esc>E) is sent at the beginning of a job,
precede it with a UEL (<Esc>%–12345X) command; whenever a printer
reset is sent at the end of a job, follow it with a UEL command.
<!-- PDF page 34 -->

Table 18-1   Example: Creating and Using a PCL Picture Frame

       <Esc>E                  Reset the printer.

       <Esc>&l2A             Set the page size to letter.

       <Esc>&l0O             Specify portrait orientation.

       <Esc>*c3060x3960Y     Specify a 4.25-inch wide by 5.5-inch
                          high PCL Picture Frame (4.25in. x 720
                          decipoints/in. = 3060 decipoints; 5.5in.
                          x 720 decipoints/in. = 3960 decipoints).

       <Esc>*p565x600Y       Move the cursor to the point you desire
                          as the picture frame anchor point.

       <Esc>*c0T             Set the picture frame anchor point to
                          the current cursor position.

       <Esc>*c8.5k11L        Specify that the original HP-GL/2 plot
                          size is 8.5 inches wide by 11 inches
                          high. This sets up a scaling factor of 2:1
                          because the original HP-GL/2 plot size
                          is twice as large as the PCL Picture
                          Frame (4.25 x 5.5 inches). (If you are
                          creating a drawing within an application
                          instead of importing an existing plot, do
                          not send this command.)

       <Esc>%1B              Enter HP-GL/2 mode with the pen
                          (HP-GL/2 cursor) at the PCL cursor
                          position. In this example, the cursor
                          would be at the picture frame anchor
                          point (600 PCL Units down from the top
                          of the logical page and 565 PCL Units
                          to the right of the left logical page
                          boundary).
<!-- PDF page 35 -->

Table 18-1    Example: Creating and Using a PCL Picture Frame

IN;SP1;PU50,50;      Send the HP-GL/2 commands you
                     desire to send. (The IN command
                     defaults the pen position to the
                     HP-GL/2 origin, the lower-left corner
                     of the PCL Picture Frame.)

<Esc>%1A                Enter the PCL mode with the cursor at
                     the current HP-GL/2 pen position.

TextTextText         Send some text or more PCL
                     commands.

<Esc>E                  Reset the printer to end the job and
                     eject a page.

Figure 18-2

The previous example provides an idea of the commands involved
in printing an HP-GL/2 plot, whether importing an existing drawing or
creating one within an application. The example describes one way to
print a plot, but many things can be varied such as the picture frame
size and location, and the cursor position when entering and leaving
HP-GL/2 mode.
<!-- PDF page 36 -->

Note          If you have a page size-independent HP-GL/2 image, there is no need
to set plot size, otherwise it is good practice to set plot size.

The commands that allow you to set up a PCL Picture Frame and
enter/exit HP-GL/2 mode are discussed in detail in the rest of this
chapter. By reading the following command descriptions, you can see
how changing command parameters can affect your printed output.
