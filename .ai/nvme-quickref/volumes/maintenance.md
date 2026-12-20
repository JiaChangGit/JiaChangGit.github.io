slug: maintenance
zh: 維護與管理操作
en: Maintenance and Management
intro-zh: 更新韌體、Format、Sanitize 和寫入保護，都是做錯就很難回頭的操作。這一冊練習在送出命令之前，看清楚支援的是哪個命令、會影響誰；送出之後，看清楚現在走到哪一步。
intro-en: Firmware updates, Format, Sanitize and write protection are hard to undo. This volume practises checking, before a command is sent, which command is supported and whom it affects, and afterwards how far it has come.

=== maintenance-01
zh: 支援 Overwrite，就能只對一個 namespace 做 Overwrite 嗎？
en: Overwrite is supported. Can it be applied to a single namespace?
--- zh
不能。支援 Overwrite 說的是清除整個 NVM subsystem 的 Sanitize 命令。只清除一個 namespace 的是另一個命令，它只有 Crypto Erase。

比較兩張圖的 SANACT：Figure 451 是 Sanitize，Figure 454 是 Sanitize Namespace，能選的動作不一樣。

做不到時要說清楚，不能偷偷改成清除整顆。
--- en
No. That support refers to the Sanitize command, which covers the whole NVM subsystem. Clearing one namespace is another command, and it offers Crypto Erase only.

Compare SANACT in two figures: Figure 451 belongs to Sanitize and Figure 454 to Sanitize Namespace. Their choices differ.

If the request cannot be met, say so. Do not silently clear the whole drive instead.
--- figures
B338 361-362 | SANICAP 的 OWS、CES、BES | Sanitize 支援哪幾種方法
B451 451 | SANACT | 清除整個 subsystem，可以選哪些動作
B454 | SANACT | 只清除一個 namespace，可以選哪些動作
B217 229 | CSUPP | 這兩個命令各自有沒有支援
--- explain
需求單寫著：「只清除 7 號 namespace，使用 Overwrite。」Identify 也說支援 Overwrite，看起來可以做：

```draw 760 260 | 兩個命令的動作不同。Sanitize 清除整個 subsystem，有 Block Erase、Crypto Erase、Overwrite。Sanitize Namespace 只清除一個 namespace，只有 Crypto Erase。需求要的組合不存在。
text 190 30 "① Sanitize" middle strong
text 190 52 "整個 NVM subsystem" middle muted
box a 10 66 110 60 "Block\nErase" soft
box b 130 66 110 60 "Crypto\nErase" soft
box c 250 66 110 60 "Overwrite" accent
text 580 30 "② Sanitize Namespace" middle strong
text 580 52 "一個 namespace" middle muted
box d 400 66 110 60 "沒有\nBlock Erase" dash
box e 520 66 110 60 "Crypto\nErase" soft
box f 640 66 110 60 "沒有\nOverwrite" dash
text 380 170 "SANICAP 說支援 Overwrite，指的是 ①" middle accent
text 380 206 "需求要的是 ② 的範圍，加上 ① 的方法，規格沒有這個組合" middle
caption 依 Base 2.4 Figure 451 和 Figure 454 整理。
```

SANICAP 的位元說明支援哪些方法，但沒有說每個命令都能用。要確定能不能做，得打開命令自己的圖，看 SANACT 有哪些選擇。

所以回覆應該是：這個組合不存在，可以改成只對 7 號做 Crypto Erase，或是清除整顆。**選哪一種要由提出需求的人決定。**

用一般的 Write 把整個 namespace 蓋過一遍，也不等於 Sanitize，因為看不到的備用區塊沒有處理。方法怎麼選，見 [[Q348]]；只清除一個 namespace，見 [[Q134]]。
--- confuse
OWS 是 1，所有清除命令都能 Overwrite | 只有 Sanitize 可以
兩張圖的 SANACT 一樣 | 可以選的動作不同
寫滿一遍就等於 Sanitize | 備用區塊沒有處理到

=== maintenance-02
zh: 一個 namespace 清除成功，是不是整顆都清乾淨了？
en: One namespace was sanitized. Is the whole drive clean?
--- zh
不是。同一份 Sanitize Status log，填不同的 NSID，說的是不同的對象。成功只屬於你問的那一個。

在 Figure 312 先看這份結果屬於誰，再看 SSTAT 的狀態。要證明整顆，就要讀整個 subsystem 的那一份。

有些欄位只在某一種對象有意義，另一種會填固定的值。
--- en
No. The same Sanitize Status log describes different targets for different NSIDs. Success belongs only to the one you asked about.

In Figure 312, see first whom the result belongs to and then the state in SSTAT. For the whole drive, read the entry of the NVM subsystem.

Some fields have a meaning for one kind of target only and hold a fixed value for the other.
--- figures
B312 319 | STNSID | 這份結果說的是哪個 namespace
B312 315-316 | SSTAT 的 SOS | 最近一次清除的狀態
B312 314 | SPROG | 還在進行時，做到哪裡
B312 319 | MNSOIP | 最多可以同時清除幾個；只有整個 subsystem 的那一份才有意義
--- explain
稽核要求證明整顆碟都清除過。工程師交出一份成功的紀錄，稽核卻退件，因為裡面寫著 7 號 namespace：

```draw 760 250 | 同一份 log 有兩種對象。NSID 填整個 subsystem，得到整顆的結果。NSID 填某個 namespace，只得到那一個的結果。
box q 10 90 160 70 "讀 Sanitize\nStatus log" soft
line 170 110 236 62 arrow
line 170 140 236 190 arrow
box a 240 30 230 64 "① 對象是整個\nsubsystem"
box b 240 158 230 64 "② 對象是\n7 號 namespace"
line 470 62 516 62 arrow
line 470 190 516 190 arrow
box c 520 30 230 64 "可以證明整顆" accent
box d 520 158 230 64 "只能證明 7 號" soft
text 196 66 "NSID" middle muted
caption 依 Base 2.4 §5.2.13.1.38 和 Figure 312 整理。
```

交出去的是 ②。成功是真的，範圍不對。先看 STNSID，就知道這份紀錄在說誰。

讀欄位之前，也要先知道自己在 ① 還是 ②。例如「最多同時清除幾個」只有 ① 有意義，在 ② 會看到一個固定的大數字，不能當成能力。

就算在 ①，那個數字也是上限，不是現在還剩幾個名額。進度怎麼看，見 [[Q128]]；清除後讀出來的內容，見 [[Q127]]。
--- confuse
log 說成功，整顆就清除了 | 要看對象是誰
每個欄位在兩種對象都有意義 | 有些只適用一種
上限就是現在剩下的名額 | 還要扣掉正在進行的

=== maintenance-03
zh: 新韌體已經在 slot 2，現在跑的就是它嗎？
en: The new firmware is in slot 2. Is it running now?
--- zh
不一定。放進 slot 和開始執行是兩件事。現在執行的是哪一個，看 Firmware Slot Information 的 AFI。

Figure 215 的 AFI 有兩個部分：現在執行的 slot，和下次重設後要用的 slot。旁邊的版本字串只說明每個 slot 放了什麼。

要確認更新成功，重設之後再讀一次，不要只看 slot 裡的版本。
--- en
Not necessarily. Storing an image and running it are two things. AFI in Firmware Slot Information says which slot is running.

In Figure 215, AFI has two parts: the slot running now and the slot to be used after the next reset. The revision strings beside it say only what each slot holds.

To confirm an update, read again after the reset instead of trusting the revision in the slot.
--- figures
B215 | AFI 的 CAFS | 現在執行的是哪個 slot
B215 | AFI 的 NAFS | 下次重設之後，要換成哪個 slot
B215 | FRS1、FRS2 | 每個 slot 裡放的版本
B338 353-354 | FRMW | 有幾個 slot、能不能不重設就啟用
B187 | CA | 當時要求的動作：只存放、等重設，還是馬上啟用
--- explain
更新工具看到 slot 2 出現新的版本，就顯示「更新完成」。隔天問題又出現，現場的版本還是舊的：

```draw 760 250 | 兩個 slot 和兩個指標。slot 1 放舊版，slot 2 放新版。現在執行的指到 slot 1，下次重設後要用的指到 slot 2。重設之後，現在執行的才會指到 slot 2。
box a 250 30 240 60 "slot 1：舊版" soft
box b 250 150 240 60 "slot 2：新版" accent
box p 10 30 180 60 "① CAFS\n現在執行"
box n 10 150 180 60 "② NAFS\n重設後要用"
line 190 60 246 60 arrow
line 190 180 246 180 arrow dash
line 490 180 560 180 arrow accent
box c 564 150 186 60 "③ 重設之後，\nCAFS 才會指到這裡" soft
text 564 58 "Identify 的 FR 也是舊版" start muted
caption 依 Base 2.4 Figure 215 整理。
```

工具讀的是 slot 2 的版本字串，那只證明檔案放好了。① 還指著 slot 1，所以執行的仍然是舊版。

② 已經指向 slot 2，表示只差一次重設。是哪一種重設，要看 Firmware Commit 完成時的 Status。有些情況需要比較完整的重設，普通的 Controller Reset 不夠。

所以確認更新要做三件事：看 ①、看 Identify 的版本，並在重設之後再看一次。觀念見 [[Q136]] 和 [[Q144]]。
--- confuse
slot 裡有新版本，就是更新完成 | 還要看現在執行的是哪個 slot
NAFS 是現在執行的 slot | 是下次重設後要用的
任何重設都會換版本 | 要看 Firmware Commit 的 Status 要求哪一種

=== maintenance-04
zh: Format 填了 NSID，就只會影響那一個嗎？
en: Format names one NSID. Does it affect only that namespace?
--- zh
不一定。有些 controller 的 Format 或 secure erase 會作用在所有 namespace，填了 NSID 也一樣。

送出之前，看 Identify 的 FNA。FNS 管格式變更，SENS 管 secure erase，兩個範圍分開看。

命令上的 NSID 看起來很精確，卻不能說明實際的範圍。
--- en
Not necessarily. On some controllers, formatting or secure erase covers every namespace even if one NSID is given.

Before sending it, read FNA in Identify. FNS concerns the change of format and SENS the secure erase. Each has its own scope.

The NSID in the command looks precise but does not tell the real scope.
--- figures
B338 373-374 | FNA 的 FNS | 改變格式時，影響一個還是全部
B338 373-374 | FNA 的 SENS | secure erase 時，影響一個還是全部
B195 208 | SES | 這次有沒有要求 secure erase
N91 | 格式和保護資訊的欄位 | 還會改變哪些設定
--- explain
審查的人看到命令寫著 7 號 namespace，就核准了。執行之後，其他 namespace 的資料也不見了：

```draw 760 250 | 範圍的判斷。先看這次要求什麼。改變格式看 FNS，secure erase 看 SENS。任何一個說是全部，這筆命令就會影響所有 namespace。
box a 10 80 170 80 "① 這次要做什麼？\nSES" accent
line 180 100 236 62 arrow
line 180 140 236 184 arrow
box b 240 30 200 64 "改變格式\n看 FNS" soft
box c 240 152 200 64 "secure erase\n看 SENS" soft
line 440 62 496 102 arrow
line 440 184 496 144 arrow
box d 500 80 250 84 "② 有一個說「全部」，\n就會影響所有 namespace" accent
text 625 196 "和命令填的 NSID 無關" middle muted
caption 依 Base 2.4 Figure 338 的 FNA 和 Figure 195 整理。
```

① 決定要看哪個欄位。只改格式，看 FNS；有要求 secure erase，還要看 SENS。**FNS 說只影響一個，不能抵消 SENS 說的全部。**

審查時應該要求附上 FNA 的值，而不是只看命令。這個欄位在 Identify Controller 很後面的地方，很容易被跳過。

範圍不符合需求時，先停下來想別的方法，例如只清除一個 namespace 的 Sanitize，見 [[Q134]]。Format 會改變哪些東西，見 [[Q120]]。
--- confuse
填了 NSID，就只影響那一個 | 要看 FNA
FNS 和 SENS 說的是同一件事 | 一個管格式，一個管 secure erase
Format 一定會清除全部資料 | 要看 SES 和範圍

=== maintenance-05
zh: 寫入保護不能保存，重設之後就會解除嗎？
en: Write protection is not saveable. Does a reset remove it?
--- zh
不會這樣推。「能不能保存」和「會持續多久」是兩件事。會不會解除，看現在是哪一種保護狀態。

看 Figure 541 的 WPS。有的狀態要斷電才解除，有的是永久的。能力看 Identify 的 NWPC。

只做重設、沒有斷電，「直到斷電」的保護還會在。
--- en
That does not follow. Being saveable and how long a state lasts are two things. What removes the protection depends on the present state.

See WPS in Figure 541. Some states end with a power cycle, and one is permanent. The capabilities are NWPC in Identify.

A reset without a power cycle leaves the until-power-cycle protection in place.
--- figures
B541 | WPS | 現在是哪一種保護
B §8.1.18 664-666 | 狀態的說明 | 每一種持續到什麼時候
B201 | SVBL | 能不能保存，和持續多久是兩件事
B338 375 | NWPC | 支援哪幾種保護
--- explain
測試腳本最後做一次重設，打算解除所有保護，讓下一輪測試可以寫入。下一輪還是不能寫：

```draw 760 260 | 三種保護狀態和解除的條件。一般的寫入保護可以用 Set Features 解除。直到斷電的保護，重設無效，斷電後解除。永久的保護，重設和斷電都不會解除。
text 330 28 "Set Features" middle muted
text 490 28 "重設" middle muted
text 650 28 "斷電" middle muted
text 250 73 "① 寫入保護" end strong
box a1 262 46 140 42 "可以解除" accent
box a2 420 46 140 42 "還在" soft
box a3 580 46 140 42 "還在" soft
text 250 135 "② 直到斷電" end strong
box b1 262 108 140 42 "不能解除" dash
box b2 420 108 140 42 "還在" soft
box b3 580 108 140 42 "解除" accent
text 250 197 "③ 永久" end strong
box c1 262 170 140 42 "不能解除" dash
box c2 420 170 140 42 "還在" soft
box c3 580 170 140 42 "還在" soft
caption 依 Base 2.4 §8.1.18 和 Figure 541 整理。
```

腳本用重設對付 ②，當然沒有作用。先讀 WPS，才知道該用哪一種方法，遇到 ③ 就要換一顆碟測試。

SVBL 是另一個問題：Set Features 的時候，能不能要求保存。它沒有說狀態會持續多久，所以不能拿來推論重設的結果。

寫報告時，把三件事分開寫：支援哪些、現在是哪一種、怎麼解除。觀念見 [[Q65]]。
--- confuse
不能保存，重設後就會消失 | 要看是哪一種狀態
重設和斷電的效果一樣 | 「直到斷電」的保護，重設後還在
永久保護可以用 Format 解除 | 不會解除

=== maintenance-06
zh: Boot Partition 的保護狀態是 0，表示沒有保護嗎？
en: A Boot Partition protection value of 0: is it unprotected?
--- zh
不是。在這個 Feature，設定時填 0 的意思是「這個 partition 不要動」，不是解除保護。

看 Figure 542 的 BP0WPS 和 BP1WPS，要先分清楚是在設定還是在讀取。namespace 的保護是另一個 Feature，0 的意思也不同（Figure 541）。

共用一個解碼函式，就會把「不要動」顯示成「沒有保護」。
--- en
No. In this feature, a 0 in Set Features means leave this partition as it is. It does not remove protection.

See BP0WPS and BP1WPS in Figure 542, and settle first whether the value was set or read. Namespace protection is another feature, where 0 has another meaning, in Figure 541.

One shared decoder would show leave it as unprotected.
--- figures
B542 | BP0WPS、BP1WPS | 兩個 partition 各自的狀態；設定和讀取的意思不同
B541 | WPS | namespace 的保護，0 才是沒有保護
--- explain
解碼工具用同一個函式處理兩種保護，0 都顯示「未保護」。更新 Boot Partition 的時候，卻一直被拒絕：

```draw 760 250 | 同一個數字 0，在三個地方有不同的意思。namespace 的 WPS 為 0 表示沒有保護。Boot Partition 設定時填 0 表示不改變。Boot Partition 讀取時不會用 0 表示狀態。
box a 10 50 230 90 "① namespace 的\nWPS" soft
box b 265 50 230 90 "② Boot Partition\nSet Features" accent
box c 520 50 230 90 "③ Boot Partition\nGet Features" soft
text 125 170 "0：沒有保護" middle
text 380 170 "0：這個不要改" middle accent
text 635 170 "不會回報 0" middle
text 380 216 "解讀之前，先知道是哪個 Feature、哪個方向" middle muted
caption 依 Base 2.4 Figure 541 和 Figure 542 整理。
```

Boot Partition 有兩個，一筆命令同時帶兩個欄位。所以需要 ② 這種「這個不要改」的值，才能只改其中一個。namespace 的命令一次只管一個，就不需要。

現在的狀態要從 ③ 讀。其中有一種表示「由 RPMB 控制」，這時不能用一般的 Set Features 去改，見 [[Q357]]。

**同一個數字，換了 Feature 或換了方向，意思就可能不同。** 更新 Boot Partition 的流程見 [[Q147]]。
--- confuse
0 在所有保護欄位都是沒有保護 | 要看是哪個 Feature
設定 0 成功，就是解除保護了 | 意思是不改變
讀到和設定的值一定相同 | 有些值只會在讀取時出現

=== figures
B191 | 下載韌體時，這一段有多長。單位是 Dword，從 0 開始算，還要符合 Identify 回報的大小要求。 | The length of one part of a firmware download. It counts Dwords from 0 and has to fit the granularity reported in Identify.
B177 | 要做哪一種自我測試，或中止正在進行的測試。 | Which self-test to run, or the request to abort the one in progress.
B218 | 自我測試現在有沒有在跑、做到哪裡，後面接著歷次結果。用法見 [[logs-05]]。 | Whether a self-test is running and how far it is, followed by earlier results. See [[logs-05]].
B219 | 一次自我測試的結果，以及哪些欄位有效。用法見 [[logs-05]]。 | The result of one self-test and which of its fields are valid. See [[logs-05]].
B443 | 附加或分離 namespace 是同一個命令的兩種動作，用 SEL 選。看不到 namespace 時見 [[identify-02]]。 | Attaching and detaching a namespace are two actions of one command, chosen in SEL. See [[identify-02]].
B446 | 建立、刪除，或把 namespace 恢復成預設的設定，是同一個命令的三種動作。能建立幾個，見 [[identify-01]]。 | Creating, deleting and restoring the default namespace configuration are three actions of one command. See [[identify-01]] for how many fit.
N134 | 建立 namespace 時，Host 要填哪些欄位：大小、容量、格式和放在哪裡。 | The fields the host fills in when it creates a namespace: size, capacity, format and placement.
