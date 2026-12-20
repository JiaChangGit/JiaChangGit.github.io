---
layout: post
title: "NVMe Self-Study Bank: Index · Q1–328"
date: 2026-10-01 00:00:00 +0800
categories: [nvme]
permalink: /nvme/question-bank/en/
lang: en
nvme_quickref: true
nvme_qa: true
spec_teaching: true
last_modified_at: 2026-12-20
---

<div class="nvme-quickref nvme-qa spec-teaching" data-spec-series="nvme">
<nav class="qr-top" aria-label="Bank and editions"><a href="#content">Skip to content</a><a href="/nvme/question-bank/en/">Question index</a><a href="/nvme/question-bank/zh-tw/">繁體中文</a><a href="/DOCS/nvme-question-bank/index.html">Chinese tutorial HTML</a></nav>
<main id="content"><p class="qr-eyebrow">NVMe · Q1–328</p>
<div class="st-specs" aria-label="Specification editions"><span>NVM Express Base 2.4</span><span>NVM Command Set 1.3</span><span>NVMe over PCIe Transport 1.4</span></div>
<h1>NVMe Base 2.4 Self-Study Question Bank</h1><p class="qr-intro">The original 328 questions have become 191, in 26 volumes by topic. Each one gives the answer, the reason and what is easily confused. Old numbers that were merged still lead to the new question.</p><div class="qr-series">
<article><h2><a href="/nvme/question-bank/initialization/en/">Controller initialization and disable</a></h2><p class="qr-tags">Q1–Q9</p><p>A controller cannot process commands right after power-on. The host first learns what it can do, tells it where the management queue is, asks it to start, and waits until it reports ready. This volume begins there, then covers disabling, serious errors, and how the resets differ.</p></article>
<article><h2><a href="/nvme/question-bank/queues/en/">Creating and deleting I/O queues</a></h2><p class="qr-tags">Q10–Q21</p><p>Once the controller is ready, only the Admin Queue exists. The host creates the I/O queues that carry reads and writes by agreeing on how many, choosing their length and memory, and pairing each SQ with a CQ. This volume follows that order, then covers failed creation and what happens to commands when a queue is deleted.</p><dl class="st-terms" aria-label="Terms in this passage"><div><dt>SQ</dt><dd>Submission Queue</dd></div><div><dt>CQ</dt><dd>Completion Queue</dd></div></dl></article>
<article><h2><a href="/nvme/question-bank/doorbells/en/">Doorbells, the Phase Tag and a full CQ</a></h2><dl class="st-terms" aria-label="Terms in this passage"><div><dt>CQ</dt><dd>Completion Queue</dd></div></dl><p class="qr-tags">Q22–Q30</p><p>Queues live in host memory. The host and the controller each move along them, and neither can see where the other is. This volume covers how they tell each other, the host through doorbells and the controller through fields in the CQE. It then covers telling new entries from old after a wrap, what a full CQ does, and what a wrong doorbell write leads to.</p><dl class="st-terms" aria-label="Terms in this passage"><div><dt>CQE</dt><dd>Completion Queue Entry</dd></div></dl></article>
<article><h2><a href="/nvme/question-bank/commands/en/">Commands, completions and ordering</a></h2><p class="qr-tags">Q31–Q43</p><p>Every NVMe command is sent in one format and reported in another. This volume looks at what a command and a CQE contain, how to read the status, and what wrong fields lead to. The last two questions cover many commands at once, which starts first and which finishes first.</p><dl class="st-terms" aria-label="Terms in this passage"><div><dt>CQE</dt><dd>Completion Queue Entry</dd></div></dl></article>
<article><h2><a href="/nvme/question-bank/identify/en/">Identify: getting to know controllers and namespaces</a></h2><p class="qr-tags">Q44–Q53</p><p>Registers describe only the basics, and the Identify command supplies the rest. This volume covers choosing the right data, reading the common fields, and why several namespace lists exist. The second half covers three practical matters: declared support that does not match behaviour, what to read again after namespaces change, and what a firmware update can alter.</p></article>
<article><h2><a href="/nvme/question-bank/features/en/">Features: reading and changing controller settings</a></h2><p class="qr-tags">Q54–Q68</p><p>Features are the settings a controller lets the host adjust, read with Get Features and changed with Set Features. The first half covers rules shared by all features, which are the values each one has, whom it affects, when it cannot be changed and what a reset does to it. The second half compares features that are easily mixed up.</p></article>
<article><h2><a href="/nvme/question-bank/logs/en/">Log pages: status, history and support</a></h2><p class="qr-tags">Q69–Q81</p><p>A log page is data the controller keeps ready for the host, read with the Get Log Page command. This volume covers finding out which logs exist, choosing the right one, naming the target, and reading a large log completely in pieces. It ends with what remains once a log is full or the controller has been reset.</p></article>
<article><h2><a href="/nvme/question-bank/asynchronous-events/en/">Asynchronous events: how the controller notifies the host</a></h2><p class="qr-tags">Q82–Q92</p><p>A controller normally only answers the host&#x27;s commands and cannot speak first. Asynchronous events work around this. The host leaves a command waiting, and the controller answers it when something happens. This volume starts with that method, then covers reading an event, what to do after receiving one, and what it means when an event does not arrive or does not match the data.</p></article>
<article><h2><a href="/nvme/question-bank/errors/en/">Errors: understanding why a command failed</a></h2><p class="qr-tags">Q93–Q106</p><p>When a command fails, the controller gives the reason in the Status field of the CQE and sometimes leaves more in a log. This volume starts with status codes that are easily misread, then covers how far one error reaches, and ends with using the logs to find the cause and judging records that do not agree. How to read the parts of the Status field is covered in the commands volume.</p></article>
<article><h2><a href="/nvme/question-bank/recovery/en/">Recovery: what to do when a command does not answer</a></h2><p class="qr-tags">Q107–Q117</p><p>A command that does not finish may only be slow, or something may be broken. This volume first shows how to see where a command is stuck and how long to wait. It then covers what the Abort command can do and what it cannot promise, and ends with the ways to recover and which commands may be sent again after a reset.</p></article>
<article><h2><a href="/nvme/question-bank/format-sanitize/en/">Format and Sanitize: changing the format and erasing data</a></h2><p class="qr-tags">Q118–Q135</p><p>Both commands make the existing data disappear, but for different reasons. Format changes how data is laid out, and Sanitize removes data thoroughly. This volume compares the two, then explains what each can do, what blocks it, what is not allowed while it runs, and how to confirm the result. The last questions deal with failure, resets, and erasing a single namespace.</p></article>
<article><h2><a href="/nvme/question-bank/firmware-boot/en/">Firmware update and Boot Partitions</a></h2><p class="qr-tags">Q136–Q148</p><p>A firmware update has three steps, download, commit and activation, and each can go wrong in the field. This volume starts from what gets reported: which slot information to read, the rules for downloaded pieces, how to choose a Commit Action, and what the device does after a power loss or a failed load. The last two questions cover Boot Partitions, which are updated with the same commands as controller firmware but serve another purpose.</p></article>
<article><h2><a href="/nvme/question-bank/self-test/en/">Self-test: letting the device check itself</a></h2><p class="qr-tags">Q149–Q156</p><p>Device Self-test lets the controller examine itself and its media in the background. The command only starts the test, and the result is read from a log. Each question here covers one thing.</p></article>
<article><h2><a href="/nvme/question-bank/namespace-management/en/">Namespaces: create, attach and delete</a></h2><p class="qr-tags">Q157–Q173</p><p>A namespace goes through creation, attachment to a controller, detachment and deletion. Different commands handle each step and the host sees different results, so the most common complaint is that something was done but cannot be seen. This volume starts from situations met at work: how to confirm support, how to fill in size when creating, how to read a failed Status, and what the host and other controllers see after attach, detach and delete. The last questions cover what survives a reset and how private and shared namespaces differ.</p></article>
<article><h2><a href="/nvme/question-bank/reset-shutdown/en/">Shutdown, power loss and after a reset</a></h2><p class="qr-tags">Q174–Q187</p><p>Question 8 in the initialization volume explains how a reset and a shutdown differ. This volume starts from situations met at work: what to wait for before removing power, what to read after a sudden power loss, and whether half-finished work survives a reset.</p></article>
<article><h2><a href="/nvme/question-bank/health/en/">Power states, temperature and SMART health</a></h2><p class="qr-tags">Q188–Q204</p><p>A device that slows down, heats up or nears the end of its life leaves clues in the controller. This volume starts from those situations, shows where the clues are, and points out the numbers that are easily misread.</p></article>
<article><h2><a href="/nvme/question-bank/persistent-events/en/">Persistent Event Log: reconstructing what happened</a></h2><p class="qr-tags">Q205–Q216</p><p>When a device comes back for analysis, the first question is what it went through. The Persistent Event Log keeps major events inside the device, and neither power loss nor reset removes them. This volume covers what it records, how to read it completely, and what to think when the times look wrong.</p></article>
<article><h2><a href="/nvme/question-bank/keep-alive/en/">Keep Alive: checking that the other side is still there</a></h2><p class="qr-tags">Q217–Q222</p><p>Keep Alive is a countdown. As long as the host is heard from, it starts over; after too long a silence, the controller concludes that contact is lost and stops. This volume starts from setting it up and from timeouts that seem to make no sense.</p></article>
<article><h2><a href="/nvme/question-bank/memory/en/">HMB, CMB and PMR: memory lent in both directions</a></h2><dl class="st-terms" aria-label="Terms in this passage"><div><dt>HMB</dt><dd>Host Memory Buffer</dd></div><div><dt>CMB</dt><dd>Controller Memory Buffer</dd></div><div><dt>PMR</dt><dd>Persistent Memory Region</dd></div></dl><p class="qr-tags">Q223–Q236</p><p>Commands, data and queues usually live in host memory. NVMe adds three optional arrangements. One lets the controller borrow host memory, and the others let the host use memory on the controller. Each question here is told by one main figure, and the text follows its numbers.</p></article>
<article><h2><a href="/nvme/question-bank/security/en/">Security: locking, unlocking and prohibiting commands</a></h2><p class="qr-tags">Q237–Q245</p><p>NVMe has two separate kinds of restriction. One protects data and belongs to a security protocol such as TCG, which NVMe only carries. The other prohibits certain commands, is called Lockdown, and is defined by NVMe itself. Knowing which one applies tells you where to lift it.</p></article>
<article><h2><a href="/nvme/question-bank/virtualization/en/">Multiple controllers and virtualization</a></h2><p class="qr-tags">Q246–Q255</p><p>An NVM subsystem can hold several controllers, either to give a host several paths or to hand parts of the device to separate virtual machines. This volume first covers how primary and secondary controllers relate, how resources are divided, when a secondary controller is usable, and whether the resources survive a reset. The second half covers multiple paths: whether other paths are affected when one controller is reset, and how ANA tells which path to use.</p></article>
<article><h2><a href="/nvme/question-bank/capacity/en/">Capacity: from the whole device down to a namespace</a></h2><p class="qr-tags">Q256–Q267</p><p>Capacity can first be divided into large parts, and namespaces are cut from those. Each question here covers one thing: what the layers are, how to look them up, how to divide them, and what changes afterwards.</p></article>
<article><h2><a href="/nvme/question-bank/media/en/">Media and ownership: which part holds the data</a></h2><p class="qr-tags">Q268–Q275</p><p>One device can be divided from several points of view, such as failure, wear or where data is written. Each question here covers one thing and keeps the names apart.</p></article>
<article><h2><a href="/nvme/question-bank/pointers/en/">PRP and SGL: telling the controller where the data is</a></h2><dl class="st-terms" aria-label="Terms in this passage"><div><dt>PRP</dt><dd>Physical Region Page, a data-page pointer</dd></div><div><dt>SGL</dt><dd>Scatter Gather List</dd></div></dl><p class="qr-tags">Q276–Q285</p><p>A command has no room for data, so it says where in memory the data is. There are two ways to write that. PRP works in memory pages and SGL in blocks of any length. This volume shows in figures how each one reaches the data, and what happens when it is written wrongly.</p><dl class="st-terms" aria-label="Terms in this passage"><div><dt>PRP</dt><dd>Physical Region Page, a data-page pointer</dd></div><div><dt>SGL</dt><dd>Scatter Gather List</dd></div></dl></article>
<article><h2><a href="/nvme/question-bank/interrupts/en/">Interrupts: how the controller calls the host to look</a></h2><p class="qr-tags">Q286–Q296</p><p>After writing a CQE, the controller uses an interrupt to call the host. The interrupt is only a reminder; the result is always in the CQ. Each question here has one figure, showing how the reminder is sent, how it is held back, and where to look when reminder and result do not match.</p></article>
<article><h2><a href="/nvme/question-bank/data-io/en/">Reading and writing data: what success guarantees</a></h2><p class="qr-tags">Q321–Q328</p><p>A successful read or write promises less than one may think. The data may still sit in a cache, may be mixed with another write, or may never have been checked. This volume starts from doubts met in practice and shows what each command guarantees and what it does not.</p></article>
</div><section><h2>How to use this bank</h2><ol><li>To look something up, search below for a status name, a field or a keyword, then read the answer to that question.</li><li>To cite the specification, open the detailed Chinese edition and follow the figures and pages it lists.</li><li>Before judging firmware, check that the conditions apply, then look at the wording. Shall is a requirement, should a recommendation and may a permission. Undefined means that the specification sets no result.</li></ol><p>The scope is the three specifications as used by PCIe SSDs, without NVMe over Fabrics or PCIe link and packet details.</p></section>
<div class="qa-controls" hidden><label>Search this page <input type="search" id="qa-search" placeholder="Question number, field or keyword"></label><output id="qa-count" aria-live="polite"></output></div>
<section id="question-index"><h2>All questions</h2><ol class="qa-index">
<li class="qa-search-item"><a href="/nvme/question-bank/initialization/en/#q-001">Q1 · What do CAP and VS tell the host about a controller?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/initialization/en/#q-002">Q2 · Q10 · Why is the Admin Queue set up through registers, and why does the order matter?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/initialization/en/#q-003">Q3 · Q7 · How long after setting EN is the controller ready, and how do the two ready modes differ?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/initialization/en/#q-004">Q4 · Q177 · After clearing CC.EN, when may the host enable the controller again?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/initialization/en/#q-005">Q5 · May the host send commands or write doorbells while RDY=0?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/initialization/en/#q-006">Q6 · Q105 · Q181 · Q311 · What does CSTS.CFS=1 mean, and how does the host recover?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/initialization/en/#q-008">Q8 · Q174 · Q250 · Q318 · How do disable, the resets and shutdown differ?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/initialization/en/#q-009">Q9 · Q21 · Q178 · Q314 · What survives a Controller Reset, and what is gone?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/queues/en/#q-011">Q11 · Q14 · What limits apply to a queue&#x27;s length and memory?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/queues/en/#q-012">Q12 · How are I/O queues created, and why does the CQ come before the SQ?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/queues/en/#q-013">Q13 · Q30 · Can several SQs share a CQ, and how is each result matched to its command?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/queues/en/#q-015">Q15 · What does the status say when creating a queue fails?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/queues/en/#q-016">Q16 · What does Number of Queues report?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/queues/en/#q-017">Q17 · Q18 · Why must SQs be deleted before their CQ?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/queues/en/#q-019">Q19 · Q20 · Q313 · What happens to unfinished commands when an SQ is deleted?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/doorbells/en/#q-022">Q22 · When does the host write the SQ doorbell and the CQ doorbell?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/doorbells/en/#q-023">Q23 · Q25 · What happens when a doorbell gets a wrong value or the wrong queue?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/doorbells/en/#q-024">Q24 · Where is each queue&#x27;s doorbell?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/doorbells/en/#q-026">Q26 · Q27 · After a queue wraps, how does the host tell new results from old?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/doorbells/en/#q-028">Q28 · Q29 · Q40 · What happens when a CQ is full, and how does it recover?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/commands/en/#q-031">Q31 · What does one command contain?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/commands/en/#q-032">Q32 · Q93 · What status follows when a command is filled in wrongly?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/commands/en/#q-033">Q33 · Why does a wrong NSID give two different statuses?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/commands/en/#q-034">Q34 · Q37 · What does a CQE tell the host?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/commands/en/#q-035">Q35 · Q36 · Q98 · How is the status read, and may a failed command simply be sent again?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/commands/en/#q-038">Q38 · Q39 · Do commands finish in the order they were sent?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/commands/en/#q-041">Q41 · Q42 · Q43 · When several SQs hold commands, which does the controller serve first?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/identify/en/#q-044">Q44 · Q46 · Q47 · Q48 · How does one Identify command return so many kinds of data?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/identify/en/#q-045">Q45 · How do the active and allocated namespace lists differ?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/identify/en/#q-049">Q49 · How are the identity and capability fields of Identify Controller read?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/identify/en/#q-050">Q50 · Q53 · Q297 · Q298 · Identify declares support but the command fails. What went wrong?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/identify/en/#q-051">Q51 · Q304 · Which data must be read again after namespaces change?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/identify/en/#q-052">Q52 · Which Identify data changes after a firmware update or a reset?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/features/en/#q-054">Q54 · Why can one Feature return four different things?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/features/en/#q-055">Q55 · Q67 · Q303 · What value does a Feature have after a reset or power loss?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/features/en/#q-056">Q56 · Why might Set Features be refused?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/features/en/#q-057">Q57 · When does a Feature need an NSID?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/features/en/#q-058">Q58 · Why should some Features be set during initialization?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/features/en/#q-059">Q59 · Q288 · Q289 · What is interrupt coalescing, and is the setting always followed?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/features/en/#q-060">Q60 · Is turning off the write cache related to write atomicity?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/features/en/#q-062">Q62 · How do the three power and thermal Features differ?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/features/en/#q-064">Q64 · Can the host tell the controller in advance how to handle errors?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/features/en/#q-065">Q65 · Q171 · Q172 · Q173 · What kinds of namespace write protection exist, and do they survive a reset?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/features/en/#q-066">Q66 · Q63 · Q68 · Q299 · Set Features succeeded, so why might the value read back differ?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/logs/en/#q-069">Q69 · Q80 · Which logs does the controller have, and does a failed read mean no support?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/logs/en/#q-070">Q70 · Q203 · How do Error Information and SMART differ?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/logs/en/#q-071">Q71 · Q72 · Q73 · Which log answers a given question?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/logs/en/#q-074">Q74 · Q76 · How does the host say whose data it wants from a log?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/logs/en/#q-075">Q75 · How is a large log read in pieces?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/logs/en/#q-077">Q77 · What if a log changes while it is being read?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/logs/en/#q-078">Q78 · Q210 · Do old entries disappear when a log is full?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/logs/en/#q-079">Q79 · Which logs remain after a reset or power loss?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/logs/en/#q-081">Q81 · Q319 · How can the host tell what a command will affect before sending it?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/asynchronous-events/en/#q-082">Q82 · Q85 · Why send a command in advance to wait for events, and how many are allowed?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/asynchronous-events/en/#q-083">Q83 · How does the host tell what happened from an event?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/asynchronous-events/en/#q-084">Q84 · Q90 · What two things must the host do after receiving an event?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/asynchronous-events/en/#q-086">Q86 · Q87 · Is an event lost if no AER is waiting when it happens?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/asynchronous-events/en/#q-088">Q88 · Q61 · Q309 · Something changed but no event arrived. What should be checked first?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/asynchronous-events/en/#q-089">Q89 · Q154 · Q211 · Does every operation send an event when it finishes?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/asynchronous-events/en/#q-091">Q91 · How are waiting AERs withdrawn?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/asynchronous-events/en/#q-092">Q92 · Q300 · An event arrived but the log shows nothing to match. Why?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/errors/en/#q-094">Q94 · Q95 · When status names look alike, how do you know what to correct?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/errors/en/#q-096">Q96 · Where is the problem with Data Transfer Error, Internal Error and Namespace Not Ready?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/errors/en/#q-097">Q97 · When a command is aborted, how does the status tell who caused it?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/errors/en/#q-099">Q99 · Q103 · Q301 · Does every failed command add an entry to the Error Information log?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/errors/en/#q-100">Q100 · Q101 · Q102 · How is an error entry traced back to the command and the field?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/errors/en/#q-104">Q104 · Does one failed command affect the others?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/errors/en/#q-106">Q106 · Q204 · Q302 · Q320 · When different records disagree, how do you judge whether the firmware is wrong?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/recovery/en/#q-107">Q107 · Q109 · How does Abort name its target, and how many may be sent at once?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/recovery/en/#q-110">Q110 · Q108 · Q111 · Once Abort completes successfully, has the target really stopped?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/recovery/en/#q-112">Q112 · Q312 · How many CQEs follow an Abort, and in what order?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/recovery/en/#q-113">Q113 · Q114 · After a timeout, what can be done to recover, and is there a fixed order?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/recovery/en/#q-115">Q115 · Q179 · After a reset, what becomes of unfinished commands, and may they be sent again?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/recovery/en/#q-116">Q116 · How long is too long? Does the specification say?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/recovery/en/#q-117">Q117 · A command does not finish. How do you see where it is stuck?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/format-sanitize/en/#q-118">Q118 · Q126 · How do you find out which erase methods a device supports?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/format-sanitize/en/#q-119">Q119 · How do Format, Secure Erase and Sanitize differ?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/format-sanitize/en/#q-120">Q120 · Q124 · What does Format change, and what must be read again afterwards?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/format-sanitize/en/#q-121">Q121 · Why is a Format command usually rejected?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/format-sanitize/en/#q-122">Q122 · Q129 · Which commands may be sent while a Format or sanitize is running?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/format-sanitize/en/#q-123">Q123 · Q125 · Power was lost or a reset came during Format. How do you tell whether it finished?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/format-sanitize/en/#q-127">Q127 · What is read after a sanitize, and what is NDAS for?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/format-sanitize/en/#q-128">Q128 · Q306 · The Sanitize command succeeded, so why is it still in progress, and how is progress read?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/format-sanitize/en/#q-130">Q130 · Does a sanitize stop when a reset or power loss comes halfway?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/format-sanitize/en/#q-131">Q131 · Q132 · How do you recover from a failed sanitize?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/format-sanitize/en/#q-133">Q133 · How does the host learn that a sanitize has ended?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/format-sanitize/en/#q-134">Q134 · Q135 · How is a single namespace sanitized, and does it affect the others?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/firmware-boot/en/#q-136">Q136 · Before updating, how do you learn the slot count, which slot is writable and which is running?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/firmware-boot/en/#q-137">Q137 · Q138 · If a download comes in several pieces, what happens when one is missing or two overlap?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/firmware-boot/en/#q-139">Q139 · Q140 · How is the Firmware Commit action chosen, and how does immediate activation differ from waiting for a reset?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/firmware-boot/en/#q-141">Q141 · Q145 · When firmware activates without a reset, what does the host see and what must it check afterwards?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/firmware-boot/en/#q-142">Q142 · Q143 · What does the device do if power fails mid-update, or the new firmware fails to load?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/firmware-boot/en/#q-144">Q144 · Q305 · Firmware Commit reported success, so why is the version still the old one?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/firmware-boot/en/#q-146">Q146 · Q148 · What is a Boot Partition, and how does it differ from a firmware update?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/firmware-boot/en/#q-147">Q147 · How do you avoid ending up unable to boot when updating a Boot Partition?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/self-test/en/#q-149">Q149 · What does a self-test cover?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/self-test/en/#q-150">Q150 · A short test or an extended one?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/self-test/en/#q-151">Q151 · What happens if another self-test is sent while one is running?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/self-test/en/#q-152">Q152 · How do you see how far the test has come?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/self-test/en/#q-153">Q153 · A test has ended. How do you tell passed, failed and aborted apart?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/self-test/en/#q-155">Q155 · The test failed. How do you find where?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/self-test/en/#q-156">Q156 · Q307 · The test is over, but its result is not in the list. Why?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/namespace-management/en/#q-157">Q157 · Before managing namespaces, how do you confirm support?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/namespace-management/en/#q-158">Q158 · When creating a namespace, why are size and capacity filled in separately?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/namespace-management/en/#q-159">Q159 · When creating fails, how does the Status show why?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/namespace-management/en/#q-160">Q160 · Q162 · Q248 · Creation succeeded, so why can the host not see the namespace?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/namespace-management/en/#q-161">Q161 · Q163 · How are controllers chosen when attaching or detaching, and what if a namespace is attached twice?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/namespace-management/en/#q-164">Q164 · Q165 · Q315 · After a detach, why do some commands still succeed?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/namespace-management/en/#q-166">Q166 · Does a namespace have to be detached before it is deleted?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/namespace-management/en/#q-167">Q167 · Q168 · Q251 · A namespace changed. How do hosts on other controllers learn of it, and what if the list overflows?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/namespace-management/en/#q-169">Q169 · After a reset or power cycle, do namespaces and attachments remain?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/namespace-management/en/#q-170">Q170 · Q247 · How do private and shared namespaces differ?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/reset-shutdown/en/#q-175">Q175 · The firmware version stayed the same after a reset. Does the kind of reset matter?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/reset-shutdown/en/#q-176">Q176 · Q180 · A reset came halfway through some work. How do you tell what is still there?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/reset-shutdown/en/#q-182">Q182 · Q185 · Shutdown is coming and commands are still unfinished. What should the host do?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/reset-shutdown/en/#q-183">Q183 · After a shutdown is requested, when may power really be removed?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/reset-shutdown/en/#q-184">Q184 · How do a normal shutdown, an abrupt shutdown and a sudden power loss differ?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/reset-shutdown/en/#q-186">Q186 · Q308 · The host shut down normally, so why did Unexpected Power Losses go up?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/reset-shutdown/en/#q-187">Q187 · After a sudden power loss, which records come first?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/health/en/#q-188">Q188 · Q189 · How do you find out which power states a device offers?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/health/en/#q-190">Q190 · Q192 · Q317 · The first read after an idle period is slow. Is that normal?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/health/en/#q-191">Q191 · Q195 · Autonomous transitions are on, so why does the device never enter a low-power state?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/health/en/#q-193">Q193 · Q194 · Performance suddenly dropped. How do you tell whether it is cooling itself?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/health/en/#q-196">Q196 · Q202 · SMART shows a Critical Warning. What has happened?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/health/en/#q-197">Q197 · How long will this drive last, and which number tells?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/health/en/#q-198">Q198 · Q199 · Which SMART numbers show how busy a device is?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/health/en/#q-200">Q200 · Q201 · The sensors and the SMART temperature disagree. Which one counts?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/persistent-events/en/#q-205">Q205 · One drive recorded overheating and another did not. Is something broken?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/persistent-events/en/#q-206">Q206 · Q207 · Q212 · Command Sequence Error halfway through reading. What went wrong?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/persistent-events/en/#q-208">Q208 · Q209 · Which event should you look for when tracing something in the past?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/persistent-events/en/#q-213">Q213 · How can you be sure the log was read completely?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/persistent-events/en/#q-214">Q214 · Q215 · The time was set, so why does it read behind a while later?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/persistent-events/en/#q-216">Q216 · Q310 · Two events show their times in the wrong order. Is the record wrong?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/keep-alive/en/#q-217">Q217 · Does a device attached through PCIe need Keep Alive?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/keep-alive/en/#q-218">Q218 · Q221 · Why does the Keep Alive time read back differently, and does it survive a reset?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/keep-alive/en/#q-219">Q219 · Q222 · I/O never stopped, so why did Keep Alive time out?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/keep-alive/en/#q-220">Q220 · What does the host see after a Keep Alive timeout?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/memory/en/#q-223">Q223 · Q236 · HMB, CMB and PMR: whose memory is it, and who uses it?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/memory/en/#q-224">Q224 · Q225 · How does the host lend memory, and what if it does not match the request?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/memory/en/#q-226">Q226 · Q227 · When may the host take HMB back, and what about after a reset?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/memory/en/#q-228">Q228 · Q229 · Q230 · Why place a queue or data in CMB, and what if it is placed wrongly?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/memory/en/#q-231">Q231 · After a reset, are the settings and contents of CMB still there?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/memory/en/#q-232">Q232 · Q233 · Q234 · When may PMR be read and written, and what if it is written too early?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/memory/en/#q-235">Q235 · After a power loss, how do you know the data in PMR is really intact?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/security/en/#q-237">Q237 · To lock a drive with TCG, which part do NVMe commands play?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/security/en/#q-238">Q238 · Q239 · The command succeeded, so why is the drive still locked?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/security/en/#q-240">Q240 · Q241 · What errors appear on a locked device, and does a restart unlock it?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/security/en/#q-242">Q242 · What can Lockdown prohibit, and what can it not?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/security/en/#q-243">Q243 · Q316 · It was locked down, so why does the command still run?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/security/en/#q-244">Q244 · How do you see which commands are prohibited now?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/security/en/#q-245">Q245 · Does Lockdown survive a power cycle?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/virtualization/en/#q-246">Q246 · How do primary and secondary controllers relate?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/virtualization/en/#q-249">Q249 · When one controller is reset, can other paths still reach the same namespace?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/virtualization/en/#q-252">Q252 · With several paths available, how do you know which one to use?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/virtualization/en/#q-253">Q253 · When can a secondary controller be used, and how do Online and Offline differ?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/virtualization/en/#q-254">Q254 · How are queues and interrupts divided among secondary controllers?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/virtualization/en/#q-255">Q255 · After a reset or power cycle, are the assigned resources still there?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/capacity/en/#q-256">Q256 · NVM Set, Endurance Group and namespace: which contains which?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/capacity/en/#q-257">Q257 · Where do you find out which Sets and Groups exist?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/capacity/en/#q-258">Q258 · Q259 · How do you choose the place of a new namespace?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/capacity/en/#q-260">Q260 · How does Endurance Group health differ from SMART?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/capacity/en/#q-261">Q261 · How do you get notified that one Group is wearing out?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/capacity/en/#q-262">Q262 · Which number shows the capacity still available?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/capacity/en/#q-263">Q263 · Q266 · Where does the capacity go when a namespace is deleted?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/capacity/en/#q-264">Q264 · Q267 · Can the host create and delete Endurance Groups and NVM Sets?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/capacity/en/#q-265">Q265 · Creation failed. Was it capacity or identifiers?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/media/en/#q-268">Q268 · Are domain, Set, Group and Media Unit nested layers?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/media/en/#q-269">Q269 · What is a domain, and when does it matter?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/media/en/#q-270">Q270 · What is a Reclaim Unit, and why should the host know about it?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/media/en/#q-271">Q271 · How does a write say which pile it belongs to?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/media/en/#q-272">Q272 · Q273 · A Media Unit is nearly worn out. Is the namespace on it lost?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/media/en/#q-274">Q274 · How does the host learn that the media is getting worse?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/media/en/#q-275">Q275 · Does the same number always mean the same thing?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/pointers/en/#q-276">Q276 · Q277 · PRP2 is sometimes data and sometimes a list. How do you tell?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/pointers/en/#q-278">Q278 · Q279 · How does a PRP List go on for large data, and which addresses must be aligned?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/pointers/en/#q-280">Q280 · Q282 · Q284 · Q285 · What error appears when the data address is wrong?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/pointers/en/#q-281">Q281 · How does an SGL string together data that is spread around?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/pointers/en/#q-283">Q283 · When is PRP used, and when may SGL be used?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/interrupts/en/#q-286">Q286 · Q287 · Must every CQ have its own interrupt, or can one be shared?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/interrupts/en/#q-290">Q290 · Can Interrupt Vector Configuration switch an interrupt off?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/interrupts/en/#q-291">Q291 · Q292 · While an interrupt is masked, can new results be missed?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/interrupts/en/#q-293">Q293 · Q294 · Q295 · What happens to interrupts when a vector is changed, a CQ deleted or the controller reset?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/interrupts/en/#q-296">Q296 · A result without an interrupt, or an interrupt without a result: where is the fault?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/data-io/en/#q-321">Q321 · Which limits apply to the length of a read or write, and what if it is exceeded?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/data-io/en/#q-322">Q322 · The write succeeded. Will the data survive a power loss?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/data-io/en/#q-323">Q323 · Two programs write the same place at once. Can half of each remain?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/data-io/en/#q-324">Q324 · Read, Compare and Verify all succeed. What does each prove?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/data-io/en/#q-325">Q325 · Does deleted data always read back as zeros?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/data-io/en/#q-326">Q326 · The data was corrupt, so why did the PI check miss it?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/data-io/en/#q-327">Q327 · A Copy failed partway. How do you know what was copied?</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/data-io/en/#q-328">Q328 · Does Unrecovered Read Error always mean bad media?</a></li>
</ol></section>
</main>
<nav class="qr-top" aria-label="Bank and editions"><a href="#content">Skip to content</a><a href="/nvme/question-bank/en/">Question index</a><a href="/nvme/question-bank/zh-tw/">繁體中文</a><a href="/DOCS/nvme-question-bank/index.html">Chinese tutorial HTML</a></nav>
</div>
<script>
(function(){
 const root=document.querySelector('.nvme-qa'); if(!root)return;
 root.querySelectorAll('.qa-controls').forEach(x=>x.hidden=false);
 root.querySelectorAll('[data-expand]').forEach(b=>b.addEventListener('click',()=>root.querySelectorAll('.qa-answer').forEach(d=>d.open=b.dataset.expand==='true')));
 const input=root.querySelector('#qa-search'),items=[...root.querySelectorAll('.qa-question,.qa-search-item')],output=root.querySelector('#qa-count');
 if(input)input.addEventListener('input',()=>{const q=input.value.trim().toLowerCase();let n=0;items.forEach(el=>{el.hidden=!el.textContent.toLowerCase().includes(q);if(!el.hidden)n++;});output.textContent=n+' / '+items.length;});
 function reveal(){let el=document.getElementById(decodeURIComponent(location.hash.slice(1)));if(el){for(let p=el;p;p=p.parentElement){if(p.tagName==='DETAILS')p.open=true;}el.hidden=false;}}
 addEventListener('hashchange',reveal);reveal();
 let printState=[];addEventListener('beforeprint',()=>{printState=[...root.querySelectorAll('details')].map(d=>[d,d.open]);printState.forEach(([d])=>d.open=true);});addEventListener('afterprint',()=>printState.forEach(([d,open])=>d.open=open));
 const toggle=root.querySelector('[data-theme-toggle]');if(toggle)toggle.addEventListener('click',()=>{const dark=document.documentElement.dataset.theme?document.documentElement.dataset.theme==='dark':matchMedia('(prefers-color-scheme: dark)').matches;document.documentElement.dataset.theme=dark?'light':'dark';});
})();
</script>
