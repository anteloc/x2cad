# RO, Rotate Coordinate System

> PCL 5 Printer Language Technical Reference Manual, Part II, Chapter 19 "The Configuration and Status Group"; PDF pages 80-84.

<!-- PDF page 80 -->

This command rotates the printer’s coordinate system relative to the
default HP-GL/2 coordinate system, in the following increments of
rotation: 90°, 180°, and 270°. Use RO to orient your drawing vertically
or horizontally, or to reverse the orientation.

         RO angle[;] or

         RO [;]

 Parameter        Format            Functional Range         Default

 angle            clamped integer   0°, 90°, 180°, or 270°   0°

The printer interprets the command parameters as follows:

-  No Parameter — Defaults the orientation of the coordinate
    system to 0°. Equivalent to (RO0). This is the same as PCL’s
    current orientation.
-  Angle — Specifies the degree of rotation:
    0 Sets the orientation to PCL’s current orientation.

    90 Rotates and shifts the coordinate system 90 degrees in a
    positive angle of rotation from PCL’s current orientation.

    180 Rotates and shifts the coordinate system 180 degrees in a
    positive angle of rotation from PCL’s current orientation.

    270 Rotates and shifts the coordinate system 270 degrees in a
    positive angle of rotation from PCL’s current orientation.

### Angle of Rotation

Note          A positive angle of rotation is in the direction of the +X-axis to the
+Y-axis as shown below. (A negative angle of rotation is not allowed in
the RO command.)
<!-- PDF page 81 -->

       Figure 19-14Angle of rotations

Note   The relationship of the X-axis to Y-axis can change as a result of the
       scaling point or scaling factor changes, thus changing the direction of
       a positive angle of rotation.

       The physical location of the pen does not change when you rotate
       the coordinate system. The printer updates the pen’s X,Y coordinate
       location to reflect the new orientation.

       The scaling points P1 and P2 rotate with the coordinate system.
       However, they maintain the same X,Y coordinate values as before
       the rotation. This means that P1 and P2 can be located outside of
       the PCL Picture Frame. Follow the (RO90) or (RO270) commands
       with (IP) or (IR) to relocate points P1 and P2 to the lower-left and
       upper-right corners of the picture frame.

       When the RO command is used, the soft-clip window, if defined, is
       also rotated, and any portion that is rotated outside of the picture
       frame is clipped to the picture frame boundaries. The soft-clip window
       can be set equal to the picture frame by issuing an “IW;” command
       (see Figure 19-17).
<!-- PDF page 82 -->

Note          The RO command also rotates the contents of the polygon buffer.

The RO command remains in effect until the rotation is changed by
another RO command, or the printer is initialized.

Figure 19-15 shows the default orientation and the result of rotating
the orientation without relocating P1 and P2.

Figure 19-15Using the RO Command Without Using the IP
              Command
<!-- PDF page 83 -->

     Figure 19-16 shows the locations of P1 and P2 when you follow the
     rotation with the IP command.

     Figure 19-16Using IP after the RO Command

     When you set-up a soft-clip window (see the IW command), RO
     also rotates the window. If a portion of a window rotates outside the
     hard-clip limits, it is clipped. Note that IP does not affect the window
     limits. Use IW to reset the window to the size of the PCL Picture
     Frame.
<!-- PDF page 84 -->

Figure 19-17Using IP and IW after the RO Command

Table 19-17

 Related Commands               Group

 IP, Input P1 and P2            The Configuration/Status Group

 IR, Input Relative P1 and P2

 IW, Input Window
