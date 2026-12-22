---
layout: post
title: "A guide to CXLMC: is shared memory still right after one machine crashes?"
date: 2026-12-22 22:00:00 +0800
permalink: /papers/cxlmc/en/
categories: ["CXL"]
tags: ["CXL"]
lang: en
description: "When a machine crashes, data that was not written back is lost. CXLMC runs the real program and tries a crash at every place where it would change what is read later. That exposes bugs in which other machines read broken data."
nvme_quickref: true
nvme_qa: true
spec_teaching: true
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="nvme">
<nav class="qv-top" aria-label="Versions"><a href="/DOCS/paper-guides/cxlmc.html">Full guide with figures (Chinese)</a><a href="/papers/cxlmc/zh-tw/">中文</a></nav>
<main id="content"><section class="qv-question"><p>When a machine crashes, data that was not written back is lost. CXLMC runs the real program and tries a crash at every place where it would change what is read later. That exposes bugs in which other machines read broken data.</p>
<h2>Why can data written to CXL shared memory disappear when a machine crashes?</h2>
<p>New data stays in that machine's own cache until it is written back. If the machine crashes first, the latest values are gone, while the other machines keep running.</p>
<h2>Does GPF not write the cache back?</h2>
<p>GPF writes back before power is lost. It may not finish when the board, the CPU, the power supply or a cable fails. The paper assumes that a crashed machine writes nothing back; even if GPF always worked, two of the bugs would remain.</p>
<h2>How does this differ from crashes with persistent memory?</h2>
<p>Programs for persistent memory assume that the whole system stops, recovers and then works again. Here a single machine may crash, so recovery has to run alongside normal work.</p>
<h2>What usually goes wrong, and why do tests miss it?</h2>
<p>Most often a flush is missing: the "data is ready" mark is written back while the data is still in the cache. The crash has to fall into that short gap, so ordinary tests pass.</p>
<h2>There are so many states after a crash. Why not try them all?</h2>
<p>Many of them make no difference to the program. For each cache line CXLMC only records the interval in which the last write-back may have happened, and picks a value when something reads it.</p>
<h2>What changes when another machine reads the data?</h2>
<p>Less stays uncertain. When another machine reads a new value, that cache line is written back to shared memory, so a later crash of the writer cannot lose it.</p>
<h2>How does the tool decide where a machine crashes?</h2>
<p>Only where it changes what is read: just before a flush takes effect, and when a machine reads a value that another one has not written back. Both ways, crash and no crash, are followed.</p>
<h2>How does a real program run in it?</h2>
<p>An LLVM pass replaces memory accesses, fences and flushes with calls to CXLMC. At run time one process stands for one machine; no CXL hardware is needed.</p>
<h2>Which bugs did it find?</h2>
<p>Tables 3 and 4 of the paper: 24 bugs in 8 programs. 22 are in the six index structures of RECIPE, mostly missing flushes; 2 are in the memory allocator CXL-SHM.</p>
<h2>How long does a run take?</h2>
<p>Table 5 of the paper: about 43 seconds for the slowest program and under 6 seconds for the others. The authors measured this with a small setup of 2 processes and 10 keys; it was not repeated here.</p>
<h2>How far can the result be trusted?</h2>
<p>Every reported bug can happen in the paper's model. No report does not mean the program is correct: not every thread order is tried, and only crashes and failed assertions count as bugs.</p>
<h2>What can you use in your own programs?</h2>
<p>Write the data, wait until it is written back, then write the mark. When you get a lock, first check whether the last holder released it or crashed.</p>
<h2>What related work is there?</h2>
<p>Five directions: tools that find bugs, ways to prevent them, rules for crashes, systems that survive crashes, and hardware and protocols. The full guide says what each paper does.</p>
<p class="qv-more"><a href="/DOCS/paper-guides/cxlmc.html">Open the full guide with the figures and the places in the paper (Chinese)</a></p>
<p class="qv-source">Paper: Simon Guo, Conan Truong and Brian Demsky, CXLMC: Model Checking CXL Shared Memory Programs, ASPLOS 2026, pages 546–562, <a href="https://doi.org/10.1145/3779212.3790150">doi.org/10.1145/3779212.3790150</a>, licensed under <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. This page retells it in our own words; the measurements are the authors’.</p></section></main>
</div>
