slug: security-and-other-protocols
number: 20
old: 31 32 33
title: 安全與替代協定：這條線上可以相信誰
title-en: Security and alternate protocols: whom to trust on this link

--- before
前面的章節都假設每個裝置都守規矩，錯誤只是意外。這一章換一個角度：如果有人故意搗亂呢？

第 18 章的 ACS 和第 19 章的位址轉換，已經擋住「裝置亂寫別人的記憶體」。這一章看剩下的：裝置是不是真的，路上有沒有人偷看或偷改。最後看同一組線怎麼跑別的協定。

--- story
你的伺服器放在別人的機房。有一天機器停了十分鐘，機房說只是清灰塵。

回來之後一切正常。但是你不知道：SSD 是不是原來那一顆？裡面的韌體有沒有被換過？插槽和 SSD 之間，有沒有多了一片很薄的轉接卡，把經過的資料都抄下來？

```draw 760 280 | 四個可能被動手腳的地方：被換掉的 SSD、夾在中間的轉接卡、Switch、還有裝置裡面
box a 10 70 150 76 "SSD" soft
box b 220 80 90 56 "轉接卡？" dash
box c 370 70 130 76 "Switch"
box d 600 70 150 76 "主機" accent
line 162 108 218 108 both
line 312 108 368 108 both
line 502 108 598 108 both
text 85 54 "1 是真的那顆嗎" middle strong
text 265 54 "2 有人偷看嗎" middle strong
text 435 54 "3 它可靠嗎" middle strong
line 85 148 85 186 muted
line 265 138 265 226 muted
line 435 148 435 226 muted
text 85 206 "檢查身分和韌體" middle accent
line 265 226 435 226 muted
text 350 250 "把路上的封包加密" middle accent
text 675 180 "4 進到裝置裡面之後，" middle
text 675 200 "這兩種方法都管不到" middle
caption 圖 1：不同的問題，要用不同的方法。沒有一種可以全部解決。
```

=== 先問身分：你是誰，裡面是哪一版
Vendor ID 和序號都只是數字，假的裝置可以照抄。要確認身分，得要求它做一件只有真的才做得到的事。

做法和網站的憑證很像。主機出一個每次都不同的題目，SSD 用藏在裡面的私鑰簽名，再附上憑證。主機檢查簽名對不對，憑證是不是由信任的單位發的。題目每次不同，所以錄下上一次的答案也沒有用。

這樣知道「是哪一顆」。還要再問「裡面跑的是哪一版韌體」，這叫量測（measurement）。裝置回報目前韌體的摘要，主機拿去和預期的比較。

兩個都要問。**真的 SSD，也可能裝了不該裝的韌體。**

PCIe 規格把這一套叫 CMA/SPDM。它是選用的，規定的是怎麼問、怎麼答。答案不合格時要不要用這顆 SSD，由主機的政策決定。

@ B §6.31.2 854 | 用簽名確認身分
@ B §6.31.3 854 | 量測的是現在的韌體
@ B §6.31 850 | 可以在交給虛擬機之前先查

=== 用什麼管道問：DOE
問答的內容比較長，設定空間的一個欄位放不下。所以有一個像信箱的功能，叫 DOE（Data Object Exchange）。主機把問題一段一段放進去，通知裝置；裝置準備好了，主機再一段一段拿出來。

信箱只負責送信。送達了，不表示內容可信。要看裡面的簽名對不對，才算數。

管理伺服器的晶片也可以走另一條線去問，不經過作業系統，甚至在開機之前就問。

@ B §6.30 843 | 選用的信箱
@ B §6.31 850 | 也可以走別的管道

=== 路上加密：IDE
身分沒問題，路上還是可能有人偷看。IDE（Integrity and Data Encryption）保護路上的封包，做到三件事：看不懂內容、改了會被發現、錄下來重放也會被發現。

它有兩種範圍：

```draw 760 270 | Link IDE 在每一段連線上各自加密，Switch 裡面是解開的；Selective IDE 從 SSD 到主機一路加密，Switch 看不到內容
text 10 28 "Link IDE：每一段各自加密" strong
box a1 10 44 120 50 "SSD"
box a2 310 44 140 50 "Switch\n裡面是解開的" dash
box a3 630 44 120 50 "主機"
line 132 69 308 69 both accent
line 452 69 628 69 both accent
text 220 60 "第一組鑰匙" middle accent
text 540 60 "第二組鑰匙" middle accent
text 10 160 "Selective IDE：從頭到尾" strong
box b1 10 176 120 50 "SSD"
box b2 310 204 140 40 "Switch 只轉送"
box b3 630 176 120 50 "主機"
line 132 190 628 190 both accent
text 380 180 "同一組鑰匙，中間不解開" middle accent
caption 圖 2：信得過 Switch，用上面的就夠。信不過，要用下面的。
```

用之前，兩端要先換好鑰匙。換鑰匙本身也要安全，所以通常先確認身分，再用同一套問答來送鑰匙。

開關打開，不等於已經在保護。鑰匙沒放好、設定沒完成，或中間發現有問題，狀態都是 Insecure。這時候該保密的封包，埠必須擋住不送。所以查的時候要看狀態是不是 Secure，不能只看開關。

@ B §6.33 862 | 保護哪三件事
@ B §6.33 862 | 可以一路保護到底
@ B §6.33.1 867 | 不安全時要擋住
@ B §6.33.1 867 | 發現問題就退回

=== 哪些事它管不到
加密很容易讓人以為全部都安全了。規格自己列出它不管的事：

- 封包進到裝置裡面之後。IDE 到埠為止，裡面怎麼保管鑰匙和資料，是裝置自己的責任。
- 誰和誰在講話。標頭平常沒有加密，只看得到往來，也可能猜出一些事。有選用的做法可以藏掉一部分。
- 出事會不會通知你。攻擊的人可以連錯誤訊息一起擋掉。所以很重要的系統，要定期確認對方還在，不能只等它報錯。
- 除錯用的介面。它們常常能看到裡面的資料，要一起檢查。

還有一個常見的混淆：IDE 保護的是路上的資料。資料存進 SSD 之後有沒有加密，是 SSD 自己的功能，兩個要分開看。

@ B §6.33 862 | 到埠為止
@ B §6.33 865 | 標頭可能洩漏一些事
@ B §6.33 865 | 錯誤訊息可能被擋

=== 同一組線，跑別的協定
PCIe 的插槽和線路到處都有。所以有人想：能不能用同樣的線，跑別的協定？規格留了兩種做法：

| | 替代協定（Alternate Protocol） | 混著跑（PMUX） |
|---|---|---|
| 怎麼做 | 訓練連線時問對方：要不要改跑另一種 | 連線還是 PCIe，中間夾別的封包 |
| 什麼時候決定 | 連線接通之前 | 連線接通之後，由軟體設定 |
| PCIe 還在嗎 | 看那個協定，可以一起跑 | 一直都在 |

最有名的替代協定是 CXL。它讓處理器和裝置可以直接共用記憶體，用的是和 PCIe 一樣的插槽。CXL 有自己的規格，這裡只提名字。

對查問題的人來說，要記得的是：對方不支援時，連線就照一般的 PCIe 跑。所以「插上去可以用，但是特別的功能不見了」，可能是談判沒有成功。它發生在連線接通之前，所以要讓連線斷開、從頭接通，才會再談一次。

@ B §4.2.5.2 428 | 什麼叫替代協定
@ B §4.2.5.2 429 | 沒談成就是一般的 PCIe
@ B §G 1561 | 兩種封包混著跑

--- confuse
序號對了，就是原來那一顆 | 序號可以照抄，要看簽名
身分是真的，就可以放心 | 還要量測韌體的版本
IDE 的開關打開了，就在加密 | 要看狀態是不是 Secure
有 IDE，資料存在 SSD 裡也加密了 | IDE 只管路上
插得進 PCIe 插槽的，跑的都是 PCIe | 也可能談成別的協定，例如 CXL

--- check
有人把 SSD 換成外觀和序號都一樣的假貨。哪一種檢查抓得到？ | 身分檢查。假的沒有原廠的私鑰，簽不出正確的答案。
主機和 SSD 之間有一個你不信任的 Switch。用 Link IDE 夠不夠？ | 不夠。封包在 Switch 裡會解開。要用 Selective IDE，從 SSD 到主機一路加密。
IDE 都正常，為什麼還需要 ACS 和位址轉換？ | IDE 防的是路上的人。裝置自己亂寫記憶體，要靠位址轉換和 ACS 擋。

--- next
這是最後一章。遇到問題時，不用從頭讀起：先用第 1 章的樹確認它在哪一段，再從第 1 章「從現象找章節」的表，直接翻到那一章。

--- zh
可能有人故意搗亂時，要分開問三件事：裝置是真的嗎、路上有人偷看嗎、進到裡面之後呢。

- 身分：主機出題，裝置用私鑰簽名，叫 CMA/SPDM。還要量測韌體，因為真的裝置也可能裝了不該裝的韌體。
- DOE 是送這些問答的信箱。送達不等於可信。
- IDE 保護路上的封包。Link IDE 每一段各自加密，Switch 裡面是解開的；Selective IDE 一路加密到底。
- 看狀態是不是 Secure，不能只看開關。
- 管不到的：裝置裡面、除錯介面、誰和誰在講話。錯誤訊息也可能被擋掉。

同一組線也能跑別的協定，例如 CXL。連線接通之前就談好，談不成就照一般的 PCIe 跑。

--- en
When someone may interfere on purpose, ask three questions apart: is the device genuine, is anyone listening on the way, and what happens inside.

- Identity: the host sets a challenge and the device signs it with its private key (CMA/SPDM). Measure the firmware as well, because a genuine device may run firmware it should not.
- DOE is the mailbox for these questions and answers. A delivered message is not yet a trusted one.
- IDE protects packets on the way. Link IDE encrypts each link on its own, and packets are open inside a switch. Selective IDE stays closed from one end to the other.
- Check that the state is Secure. The enable bit alone says nothing.
- Not covered: the inside of the device, debug interfaces, and who talks to whom. Error messages may be blocked too.

The same wires can carry other protocols, such as CXL. That is agreed before the link comes up; without an agreement the link runs as ordinary PCIe.
