---
title: Introducing Accelerated PyTorch Training on Mac | PyTorch
id: introducing-accelerated-pytorch-training-on-mac-pytorch
tags:
- kaggriculture-agent-training-techniques-ab3404
created: '2026-08-06T17:12:07.646048Z'
updated: '2026-08-06T19:49:41.568265Z'
source: https://web.archive.org/web/2024/https://pytorch.org/blog/introducing-accelerated-pytorch-training-on-mac/
source_domain: web.archive.org
fetched_at: '2026-08-06T17:12:07.645669Z'
fetch_provider: builtin
status: review
type: note
tier: institutional
content_type: blog
deprecated: false
summary: Introducing Accelerated PyTorch Training on Mac | PyTorch
utility_score: 14.0
---

Introducing Accelerated PyTorch Training on Mac | PyTorch
Join us in Silicon Valley September 18-19 at the 2024 PyTorch Conference.
Learn more
.
Learn
Get Started
Run PyTorch locally or get started quickly with one of the supported cloud platforms
Tutorials
Whats new in PyTorch tutorials
Learn the Basics
Familiarize yourself with PyTorch concepts and modules
PyTorch Recipes
Bite-size, ready-to-deploy PyTorch code examples
Intro to PyTorch - YouTube Series
Master PyTorch basics with our engaging YouTube tutorial series
Ecosystem
Tools
Learn about the tools and frameworks in the PyTorch Ecosystem
Community
Join the PyTorch developer community to contribute, learn, and get your questions answered.
Forums
A place to discuss PyTorch code, issues, install, research
Developer Resources
Find resources and get questions answered
Contributor Awards - 2024
Award winners announced at this year's PyTorch Conference
Edge
About PyTorch Edge
Build innovative and privacy-aware AI experiences for edge devices
ExecuTorch
End-to-end solution for enabling on-device inference capabilities across mobile and edge devices
ExecuTorch Documentation
Docs
PyTorch
Explore the documentation for comprehensive guidance on how to use PyTorch.
PyTorch Domains
Read the PyTorch Domains documentation to learn more about domain-specific libraries.
Blog & News
PyTorch Blog
Catch up on the latest technical news and happenings
Community Blog
Stories from the PyTorch ecosystem
Videos
Learn about the latest PyTorch tutorials, new, and more
Community Stories
Learn how our community solves real, everyday machine learning problems with PyTorch
Events
Find events, webinars, and podcasts
Newsletter
Stay up-to-date with the latest updates
About
PyTorch Foundation
Learn more about the PyTorch Foundation.
Governing Board
Cloud Credit Program
Technical Advisory Council
Staff
Contact Us
Become a Member
X
May 18, 2022
Introducing Accelerated PyTorch Training on Mac
by
                      
                        PyTorch
In collaboration with the Metal engineering team at Apple, we are excited to announce support for GPU-accelerated PyTorch training on Mac. Until now, PyTorch training on Mac only leveraged the CPU, but with the upcoming  PyTorch v1.12 release, developers and researchers can take advantage of Apple silicon GPUs for significantly faster model training. This unlocks the ability to perform machine learning workflows like prototyping and fine-tuning locally, right on Mac.
Metal Acceleration
Accelerated GPU training is enabled using Apple’s Metal Performance Shaders (MPS) as a backend for PyTorch. The MPS backend extends the PyTorch framework, providing scripts and capabilities to set up and run operations on Mac. MPS optimizes compute performance with kernels that are fine-tuned for the unique characteristics of each Metal GPU family. The new device maps machine learning computational graphs and primitives on the MPS Graph framework and tuned kernels provided by MPS.
Training Benefits on Apple Silicon
Every Apple silicon Mac has a unified memory architecture, providing the GPU with direct access to the full memory store. This makes Mac a great platform for machine learning, enabling users to train larger networks or batch sizes locally. This reduces costs associated with cloud-based development or the need for additional local GPUs. The Unified Memory architecture also reduces data retrieval latency, improving end-to-end performance.
In the graphs below, you can see the performance speedup from accelerated GPU training and evaluation compared to the CPU baseline:
Accelerated GPU training and evaluation speedups over CPU-only (times faster)
Getting Started
To get started, just install the latest
Preview (Nightly) build
on your Apple silicon Mac running macOS 12.3 or later with a native version (arm64) of Python.
You can also learn more about Metal and MPS on
Apple’s Metal page
.
*
Testing conducted by Apple in April 2022 using production Mac Studio systems with Apple M1 Ultra, 20-core CPU, 64-core GPU 128GB of RAM, and 2TB SSD. Tested with macOS Monterey 12.3, prerelease PyTorch 1.12, ResNet50 (batch size=128), HuggingFace BERT (batch size=64), and VGG16 (batch size=64). Performance tests are conducted using specific computer systems and reflect the approximate performance of Mac Studio.
Docs
Access comprehensive developer documentation for PyTorch
View Docs
Tutorials
Get in-depth tutorials for beginners and advanced developers
View Tutorials
Resources
Find development resources and get your questions answered
View Resources
Learn
Get Started
Tutorials
Learn the Basics
PyTorch Recipes
Introduction to PyTorch - YouTube Series
Ecosystem
Tools
Community
Forums
Developer Resources
Contributor Awards - 2024
Edge
About PyTorch Edge
ExecuTorch
ExecuTorch Documentation
Docs
PyTorch
PyTorch Domains
Blog & News
PyTorch Blog
Community Blog
Videos
Community Stories
Events
Newsletter
About
PyTorch Foundation
Governing Board
Cloud Credit Program
Technical Advisory Council
Staff
Contact Us
Become a Member
To analyze traffic and optimize your experience, we serve cookies on this site. By clicking or navigating, you agree to allow our usage of cookies. As the current maintainers of this site, Facebook’s Cookies Policy applies. Learn more, including about available controls:
Cookies Policy
.