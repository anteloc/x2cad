# Job Control

> PCL 5 Printer Language Technical Reference Manual, Part II, Chapter 24 "Programming Hints"; PDF pages 335-335.

<!-- PDF page 335 -->

### Printer Reset

Hewlett-Packard strongly recommends the use of both the <Esc>E
command and the <Esc>%–12345X command (Universal Exit
Language/Start of PJL — also referred to as the UEL Command)
at the beginning and end of each job. (The order of these commands
is critical; refer to Table 24-1 for an example.) This allows the next job
to start with the default settings as a known base. Starting with the
default environment at the beginning of each print job eliminates the
need to set every feature each time a job is run.

Table 24-1 Structure of a Typical Job
 <Esc>%–12345X                             UEL Command (exit language).
 <Esc>E                                    Printer Reset Command.

 Preamble                                 Job Control Commands.

 Page 1                                    Page Control Commands.

                                           Data

     M                                      M

 Page n                                    Page Control1 Commands.

                                           Data.
 <Esc>E                                       Printer Reset Command.
 <Esc>%–12345X                               UEL Command (exit language).
 1. If a number of consecutive pages within a job have the same format (such as
    margins, VMI, HMI, etc.), the associated page control commands only need to be
    sent once for that group of pages.

Note    The UEL Command (<Esc>%–12345X) has the same effect as the <Esc>E
command, and also enters PJL Mode of operation for printers that
support PJL. The <Esc>E command should be included to ensure
backward compatibility (the UEL command is ignored if received by a
printer that does not support PJL).

Do not perform a printer reset within a job.
