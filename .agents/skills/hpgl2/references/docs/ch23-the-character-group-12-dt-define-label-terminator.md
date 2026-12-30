# DT, Define Label Terminator

> PCL 5 Printer Language Technical Reference Manual, Part II, Chapter 23 "The Character Group"; PDF pages 288-289.

<!-- PDF page 288 -->

This command specifies the character to be used as the label
terminator and whether it is printed. Use DT to define a new label
terminator if you desire a different one or if your computer cannot use
the default (ETX, decimal code 3).

        DT label terminator[,mode;]

or

        DT;

Parameter     Format       Functional Range          Default

label         label text   any character except     ETX
terminator                 NULL, LF, EC, and ;      (decimal code 3)
                           (decimal codes 0, 5, 27,
                           and 59 respectively)
mode          clamped      0 or 1                    1 (non-printing)
              integer

The character immediately following DT is interpreted to be the
new label terminator. You must terminate all Label (LB) commands
following a DT command with the specified label terminator.

-   No Parameter— Defaults the label terminator to ETX (not a
     semicolon) and the mode to non-printing (1).
-   Label Terminator— Specifies the label terminator as the
     character immediately following the DT mnemonic. (If you
     use a space between the mnemonic and the label terminator
     parameter the space becomes the label terminator.)
<!-- PDF page 289 -->

-  Mode— Specifies whether the label terminator is printed.
0— The label terminator prints if it is a printable character and
performs its function if it is a control code.

1— (Default) The label terminator does not print if it is a printing
character and does not perform its function if it is a control code.

A DT command remains in effect until another DT command is
executed, or the printer is initialized or set to default conditions.

The following command shows how to define and print using a
non-printing label terminator:

    DT#;LBThe label terminator WILL NOT print.#;

This command would print as:

    The label terminator WILL NOT print.

This example shows how to define and use a printable label
terminator:

    DT#,0;LBThe label terminator WILL print.#;

This command would print as:

    The label terminator WILL print.#

For another example using the DT command, see the example in the
Character Plot (CP) command discussion.

Table 23-23

Related Commands                      Group

LB, Label                             The Character Group

TD, Transparent Data
