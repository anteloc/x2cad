# Performance

> PCL 5 Printer Language Technical Reference Manual, Part II, Chapter 24 "Programming Hints"; PDF pages 342-343.

<!-- PDF page 342 -->

### PCL Commands

Since PCL printers are command driven devices and each command
takes a finite amount of time to process, pages composed of a large
number of commands may not print at maximum speed. Most
commands can be used frequently on a page without adversely
affecting the printer’s performance; however, certain commands take
more time to process and therefore, if used frequently on a page,
may decrease printer performance. An excessive number of font
selections per page (selection using font characteristic commands
or selection by ID number) may decrease printer performance.

### Print Data

There is a limit on the amount of data, as well as the number of
commands, that the printer can process per page at maximum speed.

### Print Overrun

As data is received by the printer, it is processed and stored in an
intermediate format. The intermediate data is later processed and
printed. During the physical printing of a page, the page moves
through the printer at a constant speed. Thus, some pages cannot
be printed because the page’s intermediate data cannot be
processed fast enough to keep up with the physical speed of the
page as it moves through the printer. When this condition occurs,
an error number ‘‘21’’ (ERROR 21 - print overrun) is displayed on
the printer’s control panel. A page causing this error can be printed by
setting the printer’s page protection feature to ON (see next section).

### Page Protection

If enabled, page protection reserves an amount of memory for the
page image process, allowing the printer to create the entire page
image (in memory) before physically moving the paper through the
printer.
<!-- PDF page 343 -->

Note   The page protection feature is available only with additional optional
       memory on many HP LaserJet printers. (One exception is the
       LaserJet 4 printer, which supports page protection for letter-size
       paper in 300 dpi mode with the standard 2 Mbytes memory.) Refer
       to the appropriate User’s Manual for specific memory requirements.

       The Page Protection feature can be used to prevent possible ERROR
       21 conditions. ERROR 21 is reported when data is too complex for
       the printer to process concurrent with actual physical printing. A
       frequent cause of ERROR 21 when printing graphics is that the
       program sends commands to print a single point many times during
       the page run.

       Page protection can be set for letter, A4, or legal sized pages. Set
       page protection for the page size most often used.

       I/O
       The Parallel (Centronics) I/O has higher throughput than the
       RS-232C serial I/O. While text processing may not benefit from a
       faster I/O, raster graphics processing and soft font downloads will
       usually benefit from increased I/O throughput.
