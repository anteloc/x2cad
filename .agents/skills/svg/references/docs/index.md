[![W3C](https://www.w3.org/StyleSheets/TR/2021/logos/W3C)](https://www.w3.org/)

# Scalable Vector Graphics (SVG) 2

[W3C Candidate Recommendation Snapshot](https://www.w3.org/standards/types#CR) 06 October 2026

More details about this document

This version:  
<https://www.w3.org/TR/2026/CR-SVG2-20261006/>

Latest version:  
[https://www.w3.org/TR/SVG2/](index.md)

Latest editor's draft:  
<https://w3c.github.io/svgwg/svg2-draft/>

History:  
<https://www.w3.org/standards/history/SVG2/>

Implementation report:  
<https://wpt.fyi/results/svg>

Test suite:  
<https://github.com/web-platform-tests/wpt/tree/master/svg>

Single page version:  
[https://www.w3.org/TR/2026/CR-SVG2-20261006/single-page.html](https://www.w3.org/TR/SVG2/single-page.html)

Feedback:  
<https://github.com/w3c/svgwg/issues/>

Public comments:  
<www-svg@w3.org> ([archive](https://lists.w3.org/Archives/Public/www-svg/))

Editors:  
Karl Dubost, Apple, Inc. \<<karlcow@apple.com>\>

Divyansh Mangal, Microsoft Co. \<<dmangal@microsoft.com>\>

Dirk Schulze, Adobe Systems \<<dschulze@adobe.com>\>

Virali Purbey, Microsoft Co. \<<viralipurbey@microsoft.com>\>

Former Editors:  
Nikos Andronikos, Canon, Inc. \<<nikos.andronikos@cisra.canon.com.au>\>

Rossen Atanassov, Microsoft Co. \<<ratan@microsoft.com>\>

Tavmjong Bah, Invited Expert \<<tavmjong@free.fr>\>

Amelia Bellamy-Royds, Invited Expert \<<amelia.bellamy.royds@gmail.com>\>

Brian Birtles, Mozilla Japan \<<bbirtles@mozilla.com>\>

Bogdan Brinza, Microsoft Co. \<<bbrinza@microsoft.com>\>

Cyril Concolato, Telecom ParisTech \<<cyril.concolato@telecom-paristech.fr>\>

Erik Dahlström, Invited Expert \<[erik@dahlström.net](mailto:erik@xn--dahlstrm-t4a.net)\>

Chris Lilley, W3C \<<chris@w3.org>\>

Cameron McCormack, Mozilla Corporation \<<cam@mcc.id.au>\>

David Storey, Microsoft Co. \<<dstorey@microsoft.com>\>

Doug Schepers, W3C \<<schepers@w3.org>\>

Richard Schwerdtfeger, IBM \<<schwer@us.ibm.com>\>

Satoru Takagi, KDDI Corporation \<<sa-takagi@kddi.com>\>

Jonathan Watt, Mozilla Corporation \<<jwatt@jwatt.org>\>

Eric Willigers, Google

[Copyright](https://www.w3.org/policies/#copyright) © 2026 [World Wide Web Consortium](https://www.w3.org/). <span class="abbr" title="World Wide Web Consortium">W3C</span><sup>®</sup> [liability](https://www.w3.org/policies/#Legal_Disclaimer), [trademark](https://www.w3.org/policies/#W3C_Trademarks) and [permissive document license](https://www.w3.org/copyright/software-license/) rules apply.

------------------------------------------------------------------------

## Abstract

This specification defines the features and syntax for Scalable Vector Graphics (SVG) Version 2. SVG is a language based on XML for describing two-dimensional vector and mixed vector/raster graphics. SVG content is stylable, scalable to different display resolutions, and can be viewed stand-alone, mixed with HTML content, or embedded using XML namespaces within other XML languages. SVG also supports dynamic changes; script can be used to create interactive documents, and animations can be performed using declarative animation features or by using script.

## Status of This Document

*This section describes the status of this document at the time of its publication. A list of current W3C publications and the latest revision of this technical report can be found in the [W3C standards and drafts index](https://www.w3.org/TR/).*

This document is the 06 October 2026 **Candidate Recommendation Snapshot** of SVG 2. This version of SVG builds upon [SVG 1.1 Second Edition](https://www.w3.org/TR/2011/REC-SVG11-20110816/) by improving the usability of the language and by adding new features commonly requested by authors. The [Changes](changes.md) appendix lists all of the changes that have been made since SVG 1.1 Second Edition.

Comments on this Candidate Recommendation Snapshot are welcome. Feedback and error reports can be filed using [Github issues](https://github.com/w3c/svgwg/issues/). Comments can otherwise be sent to <www-svg@w3.org>, the public email list for issues related to vector graphics on the Web. This list is [archived](https://lists.w3.org/Archives/Public/www-svg/) and senders must agree to have their message publicly archived from their first posting. To subscribe send an email to <www-svg-request@w3.org> with the word `subscribe` in the subject line.

An [implementation report](https://wpt.fyi/results/svg) will be produced using the [test suite](https://github.com/web-platform-tests/wpt/tree/master/svg).

The specification includes a number of annotations that the Working Group is using to record links to meeting minutes and resolutions where specific decisions about SVG features have been made. Different coloring is also used to mark the maturity of different sections of the specification:

- a red background indicates a section that is either unchanged since SVG 1.1 (and which therefore still requires review and possible rewriting for SVG 2), or a section that is new but still requires substantial work
- a yellow background indicates a section from SVG 1.1 that has been reviewed and rewritten if necessary, or a new section that is complete and ready for the rest of the Working Group to review
- a white background indicates a section, either from SVG 1.1 or new for SVG 2, that has been reviewed by the Working Group and which is ready for wider review

In this Candidate Recommendation Snapshot, by default, the background colors indicating section maturity are hidden and only annotations that record specific requirements for SVG 2 as part of our requirements gathering exercise are visible. To view the section maturity background colors and any additional annotations, the "All annotations" alternate style sheet can be used.

This document was published by the [SVG Working Group](https://www.w3.org/groups/wg/svg/) as a Candidate Recommendation Snapshot using the [Recommendation track](https://www.w3.org/policies/process/20250818/#recs-and-notes).

Publication as a Candidate Recommendation does not imply endorsement by W3C and its Members. A Candidate Recommendation Snapshot has received [wide review](https://www.w3.org/policies/process/20250818/#dfn-wide-review), is intended to gather implementation experience, and has commitments from Working Group members to [royalty-free licensing](https://www.w3.org/policies/patent-policy/#sec-Requirements) for implementations.

This Candidate Recommendation is expected to advance to Recommendation no earlier than 01 December 2026.

This document was produced by a group operating under the [W3C Patent Policy](https://www.w3.org/policies/patent-policy/). W3C maintains a [public list of any patent disclosures](https://www.w3.org/groups/wg/svg/ipr/) made in connection with the deliverables of the group; that page also includes instructions for disclosing a patent. An individual who has actual knowledge of a patent that the individual believes contains [Essential Claim(s)](https://www.w3.org/policies/patent-policy/#def-essential) must disclose the information in accordance with [section 6 of the W3C Patent Policy](https://www.w3.org/policies/patent-policy/#sec-Disclosure).

This document is governed by the [18 August 2025 W3C Process Document](https://www.w3.org/policies/process/20250818/).

All features in this specification depend upon implementation in browsers or authoring tools. If a feature is not certain to be implemented, we define that feature as "at risk". At-risk features will be removed from the current specification, and may be included in future versions of the specification. If an at-risk feature is particularly important to authors of SVG, those authors are encouraged to give feedback to implementers regarding its priority. The following features are at risk, and may be dropped during the CR period:

- More than one ‘[title](struct.md#TitleElement)’ or ‘[desc](struct.md#DescElement)’ to provide localisation
- [Nested links](linking.md#Links)
- [vector-effect](coords.md#VectorEffectProperty) options other than non-scaling-stroke

## Acknowledgments

The SVG Working Group would like to thank the following people for contributing to this specification with patches or by participating in discussions that resulted in changes to the document: David Dailey, Eric Eastwood, Jarek Foksa, Daniel Holbert, Paul LeBeau, Robert Longson, Henri Manson, Ms2ger, Kari Pihkala, Philip Rogers, David Zbarsky.

In addition, the SVG Working Group would like to acknowledge the contributions of the editors and authors of the previous versions of SVG – as much of the text in this document derives from these earlier specifications – including:

- Patrick Dengler, Microsoft Corporation (Version 1.1 Second Edition)
- Jon Ferraiolo, ex Adobe Systems (Versions 1.0 and 1.1 First Edition; until 10 May 2006)
- Anthony Grasso, ex Canon Inc. (Version 1.1 Second Edition)
- Dean Jackson, ex W3C (Version 1.1 First Edition; until February 2007)
- 藤沢 淳 (FUJISAWA Jun), Canon Inc. (Version 1.1 First Edition)

Finally, the SVG Working Group would like to acknowledge the great many people outside of the SVG Working Group who help with the process of developing the SVG specifications. These people are too numerous to list individually. They include but are not limited to the early implementers of the SVG 1.0 and 1.1 languages (including viewers, authoring tools, and server-side transcoders), developers of SVG content, people who have contributed on the www-svg@w3.org and svg-developers@yahoogroups.com email lists, other Working Groups at the W3C, and the W3C Team. SVG 1.1 is truly a cooperative effort between the SVG Working Group, the rest of the W3C, and the public and benefits greatly from the pioneering work of early implementers and content developers, feedback from the public, and help from the W3C team.
