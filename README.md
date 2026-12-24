# OddGlue Threads

[English](#english) · [繁體中文](#繁體中文) · [ภาษาไทย](#ภาษาไทย)

An iPhone shortcut that saves Threads videos in up to 1080p, including sensitive posts your account can open. Free, open source, no ads.

> Good tools shouldn’t be complicated or cost a fortune.

---

## English

Saving a video from Threads usually means a website full of ads, a soft 720p copy, or nothing at all because the post is marked sensitive. This shortcut fixes those three things.

- **Up to 1080p.** In our tests the mobile web page stopped at 720p. OddGlue asks Threads for the desktop version and converts it on your iPhone.
- **Sensitive and private posts.** If your own Threads account can open it, you can save it.
- **Photos, videos and mixed carousels**, straight to Photos.
- **Free, open source, no ads**, in three languages, and maintained for the long run.

### Before you start

Install two free apps from the App Store:

- **[Scriptable](https://apps.apple.com/app/scriptable/id1405459188)** reads the post and holds your Threads login.
- **[a-Shell mini](https://apps.apple.com/app/a-shell-mini/id1543537943)** converts the video on your iPhone.

Then pick your language: [English](https://github.com/ChinshanKeh/OddGlue-Threads/releases/download/v1.1.0/OddGlue-Threads-EN.shortcut) · [繁體中文](https://github.com/ChinshanKeh/OddGlue-Threads/releases/download/v1.1.0/OddGlue-Threads-zh-TW.shortcut) · [ภาษาไทย](https://github.com/ChinshanKeh/OddGlue-Threads/releases/download/v1.1.0/OddGlue-Threads-TH.shortcut)

### How to use

1. Share a post to OddGlue Threads, or copy its link and run the shortcut.
2. If the post needs a login, Threads' own sign-in page opens. Close it when you are done.
3. Your photos and videos are in Photos.

For 1080p videos, a-Shell opens while it converts and then brings you back. Stay on that screen, because iOS pauses the conversion if you leave. After saving, the shortcut checks GitHub for an update.

### First run and permissions
The first time you run it, iOS asks for several permissions (Photos, Files, Scriptable, a-Shell mini, and the Threads servers it downloads from). Choose **Always Allow** every time — "Allow Once" means being asked again on every run, and "Don't Allow" stops the save. New download servers may prompt again on later runs; keep choosing Always Allow and the prompts will stop.
Tapped the wrong one? Fix it in Settings → Privacy & Security → Photos (allow Shortcuts full access), and Settings → Shortcuts → Advanced if shown, then run the shortcut again.
Run the shortcut with no link copied to open its menu: save from clipboard, or check your Threads login status.
Tested on iOS 26. Older iOS versions are untested.

### Login
Public posts need no login. Sensitive or private posts use your own Threads account: sign-in happens on Threads' own page inside Scriptable, and the session stays on your phone. If a post your account can open suddenly fails, the session has probably expired — open the menu's login-status item and sign in again. A VPN or a region mismatch can also make Threads refuse the session; try turning the VPN off and signing in again.

### Troubleshooting
- **Nothing saved / error right away:** check both helper apps are installed, then check login status from the menu and sign in again.
- **Permission prompts keep coming back:** you chose Allow Once. Re-run and choose Always Allow, or fix Photos access in Settings as above.
- **Conversion seems stuck in a-Shell mini:** stay on that screen until it returns by itself; iOS pauses it if you switch away. If it never returns, run the shortcut again.
- **Video saved but not 1080p:** that post's best available version is lower, or conversion failed and the ready-made version was saved instead — the shortcut tells you which.
- **Update prompt appeared:** choose Update to install the new version in your language, or Not now to keep using this one.

### FAQ

**Is every video 1080p?** No. You get the best version Threads offers for that post. If the conversion fails, the shortcut saves the ready-made lower resolution and tells you.

**Is it the original file?** No. Threads compresses every upload. Most 1080p videos also need converting once, because Photos cannot store the format Threads uses.

**What about HDR?** If Threads delivers an HDR source, OddGlue tries to keep it. The posts we checked were all delivered in standard range, so don't count on it.

**Where does my login go?** Nowhere. You sign in on Threads' page inside Scriptable. There is no OddGlue account and no OddGlue server.

**Will it cost money one day?** No.

Please save only what you are allowed to keep, and respect the people who made it.

---

## 繁體中文

想存脆上的影片，通常只有幾種結果：一堆廣告的下載網站、糊糊的 720p，或因為是敏感內容而完全抓不到。這個捷徑就是來解決這三件事的。

- **最高 1080p。** 我們實測手機網頁版最高只到 720p。OddGlue 會向 Threads 拿桌面版的影片，再直接在 iPhone 上轉檔。
- **敏感內容、私人帳號也可以。** 只要你自己的帳號看得到，就能存。
- **照片、影片、混合輪播**，直接進相簿。
- **免費、開源、無廣告**，三種語言，永久維護。

### 使用前準備

先到 App Store 裝兩個免費 App：

- **[Scriptable](https://apps.apple.com/app/scriptable/id1405459188)**：讀取貼文，並保存你的 Threads 登入狀態。
- **[a-Shell mini](https://apps.apple.com/app/a-shell-mini/id1543537943)**：在 iPhone 上轉檔。

再選你習慣的語言：[English](https://github.com/ChinshanKeh/OddGlue-Threads/releases/download/v1.1.0/OddGlue-Threads-EN.shortcut) · [繁體中文](https://github.com/ChinshanKeh/OddGlue-Threads/releases/download/v1.1.0/OddGlue-Threads-zh-TW.shortcut) · [ภาษาไทย](https://github.com/ChinshanKeh/OddGlue-Threads/releases/download/v1.1.0/OddGlue-Threads-TH.shortcut)

### 怎麼用

1. 把貼文分享到 OddGlue Threads，或先複製連結再執行捷徑。
2. 貼文需要登入時，會打開 Threads 自己的登入頁，登入後關閉就好。
3. 照片和影片已經在相簿裡了。

存 1080p 影片時，會打開 a-Shell 轉檔，完成後自動跳回來。過程中請停在那個畫面，切走的話 iOS 會暫停轉檔。存檔後，捷徑會向 GitHub 檢查更新。

### 第一次使用與權限
第一次執行時，iOS 會跳出好幾個權限詢問（相簿、檔案、Scriptable、a-Shell mini，以及下載來源的 Threads 伺服器）。每一次都選「永遠允許」——選「允許一次」會每次都再問，選「不允許」就存不了。之後遇到新的下載伺服器可能還會再問，繼續選「永遠允許」，問完就不再出現。
按錯了怎麼辦：到「設定 → 隱私權與安全性 → 照片」允許捷徑完整存取，如有「設定 → 捷徑 → 進階」也一併確認，然後重新執行。
沒有複製連結時直接執行捷徑，會打開選單：從剪貼簿儲存，或檢查 Threads 登入狀態。
已在 iOS 26 實測，較舊版本未測試。

### 登入
公開貼文不用登入。敏感內容或私人貼文會用你自己的 Threads 帳號：登入是在 Scriptable 裡的 Threads 官方頁面完成，登入狀態只留在你的手機。如果本來看得到的貼文突然存不了，多半是登入過期——打開選單的登入狀態項目，重新登入一次。VPN 或地區不一致也可能讓 Threads 拒絕登入狀態，可以先關掉 VPN 再重新登入。

### 常見故障
- 一開始就出錯、什麼都沒存到：先確認兩個 App 都裝了，再從選單檢查登入狀態並重新登入。
- 權限一直重複詢問：你選了「允許一次」。重新執行時改選「永遠允許」，或照上面到設定修正照片權限。
- 轉檔好像卡在 a-Shell mini：停在那個畫面等它自己跳回來，切走的話 iOS 會暫停。真的回不來，就重新執行一次捷徑。
- 影片存到了但不是 1080p：那則貼文提供的最高版本就是這樣，或轉檔失敗改存現成版本，捷徑會告訴你是哪一種。
- 跳出更新提示：選更新會安裝你語言的新版本，選稍後就繼續用目前版本。

### 常見問題

**每支影片都有 1080p 嗎？** 不一定，會存 Threads 對那則貼文提供的最高版本。轉檔失敗時，會改存現成的較低畫質版本，並且告訴你。

**這是原始檔嗎？** 不是。所有上傳的影片都會被 Threads 壓縮。大多數 1080p 影片還要再轉檔一次，因為 iPhone 相簿存不了 Threads 用的格式。

**HDR 呢？** 如果 Threads 給的來源是 HDR，會盡量保留。不過我們檢查過的貼文，拿到的都是一般動態範圍，所以請不要抱太大期待。

**我的登入資料會去哪裡？** 哪裡都不會去。登入是在 Scriptable 裡的 Threads 頁面完成。OddGlue 沒有帳號系統，也沒有伺服器。

**以後會收費嗎？** 不會。

請只儲存你有權保留的內容，也請尊重創作者。

---

## ภาษาไทย

จะเซฟวิดีโอจาก Threads ทีไร ถ้าไม่เจอเว็บที่มีแต่โฆษณา ก็ได้ไฟล์ 720p เบลอ ๆ หรือโหลดไม่ได้เลยเพราะเป็นโพสต์ละเอียดอ่อน คำสั่งลัดนี้ทำมาเพื่อแก้สามเรื่องนี้

- **สูงสุด 1080p** จากที่เราทดสอบ หน้าเว็บบนมือถือได้สูงสุดแค่ 720p OddGlue ขอเวอร์ชันเดสก์ท็อปจาก Threads แล้วแปลงไฟล์บน iPhone ของคุณเลย
- **โพสต์ละเอียดอ่อนและบัญชีส่วนตัว** ถ้าบัญชี Threads ของคุณเปิดดูได้ ก็เซฟได้
- **รูป วิดีโอ และโพสต์ที่มีทั้งสองอย่าง** เข้าแอปรูปภาพให้ครบ
- **ฟรี โอเพนซอร์ส ไม่มีโฆษณา** มีสามภาษา และดูแลต่อเนื่องระยะยาว

### ก่อนเริ่มใช้

ติดตั้งแอปฟรีสองตัวจาก App Store

- **[Scriptable](https://apps.apple.com/app/scriptable/id1405459188)** อ่านโพสต์และเก็บสถานะการเข้าสู่ระบบ Threads
- **[a-Shell mini](https://apps.apple.com/app/a-shell-mini/id1543537943)** แปลงวิดีโอบน iPhone

แล้วเลือกภาษาที่ถนัด: [English](https://github.com/ChinshanKeh/OddGlue-Threads/releases/download/v1.1.0/OddGlue-Threads-EN.shortcut) · [繁體中文](https://github.com/ChinshanKeh/OddGlue-Threads/releases/download/v1.1.0/OddGlue-Threads-zh-TW.shortcut) · [ภาษาไทย](https://github.com/ChinshanKeh/OddGlue-Threads/releases/download/v1.1.0/OddGlue-Threads-TH.shortcut)

### วิธีใช้

1. แชร์โพสต์มาที่ OddGlue Threads หรือคัดลอกลิงก์แล้วรันคำสั่งลัด
2. ถ้าโพสต์ต้องเข้าสู่ระบบ หน้าเข้าสู่ระบบของ Threads จะเปิดขึ้นมา เสร็จแล้วปิดได้เลย
3. รูปกับวิดีโออยู่ในแอปรูปภาพแล้ว

ตอนเซฟวิดีโอ 1080p แอป a-Shell จะเปิดขึ้นมาแปลงไฟล์ แล้วพากลับมาเอง ระหว่างนั้นอย่าเพิ่งสลับไปแอปอื่น เพราะ iOS จะหยุดการแปลงไฟล์ชั่วคราว หลังจากบันทึกแล้ว คำสั่งลัดจะตรวจสอบการอัปเดตบน GitHub

### การใช้ครั้งแรกและสิทธิ์
ครั้งแรกที่รัน iOS จะถามสิทธิ์หลายอย่าง (รูปภาพ ไฟล์ Scriptable a-Shell mini และเซิร์ฟเวอร์ของ Threads ที่ดาวน์โหลด) เลือก **อนุญาตเสมอ** ทุกครั้ง — ถ้าเลือก "อนุญาตครั้งเดียว" จะถูกถามใหม่ทุกครั้ง และ "ไม่อนุญาต" จะบันทึกไม่ได้ เซิร์ฟเวอร์ดาวน์โหลดใหม่ ๆ อาจถามอีกในครั้งถัดไป เลือกอนุญาตเสมอต่อไป แล้วคำถามจะหมดไป
กดผิดทำอย่างไร: ไปที่ การตั้งค่า → ความเป็นส่วนตัวและความปลอดภัย → รูปภาพ ให้สิทธิ์คำสั่งลัดเข้าถึงทั้งหมด และ การตั้งค่า → คำสั่งลัด → ขั้นสูง หากมี แล้วรันอีกครั้ง
รันคำสั่งลัดโดยไม่คัดลอกลิงก์ จะเปิดเมนู: บันทึกจากคลิปบอร์ด หรือตรวจสอบสถานะการเข้าสู่ระบบ Threads
ทดสอบบน iOS 26 แล้ว เวอร์ชันเก่ากว่ายังไม่ได้ทดสอบ

### การเข้าสู่ระบบ
โพสต์สาธารณะไม่ต้องเข้าสู่ระบบ โพสต์ละเอียดอ่อนหรือส่วนตัวใช้บัญชี Threads ของคุณเอง: เข้าสู่ระบบในหน้าเว็บของ Threads ภายใน Scriptable และสถานะการเข้าสู่ระบบอยู่บนโทรศัพท์ของคุณเท่านั้น ถ้าโพสต์ที่บัญชีของคุณเปิดดูได้อยู่ ๆ บันทึกไม่ได้ น่าจะเป็นการเข้าสู่ระบบหมดอายุ — เปิดเมนูตรวจสอบสถานะแล้วเข้าสู่ระบบอีกครั้ง VPN หรือภูมิภาคไม่ตรงกันก็ทำให้ Threads ปฏิเสธได้ ลองปิด VPN แล้วเข้าสู่ระบบใหม่

### แก้ปัญหา
- ผิดพลาดทันที ไม่ได้บันทึกอะไรเลย: ตรวจว่าติดตั้งทั้งสองแอปแล้ว จากนั้นตรวจสถานะการเข้าสู่ระบบจากเมนูและเข้าสู่ระบบอีกครั้ง
- ถามสิทธิ์ซ้ำ ๆ: คุณเลือก "อนุญาตครั้งเดียว" รันใหม่แล้วเลือกอนุญาตเสมอ หรือแก้สิทธิ์รูปภาพในการตั้งค่าตามด้านบน
- การแปลงไฟล์เหมือนค้างใน a-Shell mini: อยู่หน้าจอนั้นจนกว่าจะกลับมาเอง iOS จะหยุดชั่วคราวถ้าสลับไปแอปอื่น ถ้าไม่กลับมาจริง ๆ ให้รันคำสั่งลัดอีกครั้ง
- บันทึกวิดีโอได้แต่ไม่ใช่ 1080p: เวอร์ชันที่ดีที่สุดของโพสต์นั้นต่ำกว่านั้น หรือแปลงไฟล์ไม่สำเร็จจึงบันทึกเวอร์ชันสำเร็จรูปแทน คำสั่งลัดจะบอกว่าเป็นกรณีใด
- มีข้อความแจ้งอัปเดต: เลือกอัปเดตเพื่อติดตั้งเวอร์ชันใหม่ในภาษาของคุณ หรือเลือกไว้ทีหลังเพื่อใช้เวอร์ชันปัจจุบันต่อ

### คำถามที่พบบ่อย

**ได้ 1080p ทุกวิดีโอไหม?** ไม่เสมอไป จะได้เวอร์ชันที่ดีที่สุดเท่าที่ Threads มีให้ในโพสต์นั้น ถ้าแปลงไฟล์ไม่สำเร็จ จะบันทึกเวอร์ชันความละเอียดต่ำกว่าให้แทน พร้อมแจ้งให้รู้

**เป็นไฟล์ต้นฉบับหรือเปล่า?** ไม่ใช่ Threads บีบอัดทุกวิดีโอที่อัปโหลด และวิดีโอ 1080p ส่วนใหญ่ต้องแปลงอีกหนึ่งรอบ เพราะแอปรูปภาพเก็บฟอร์แมตที่ Threads ใช้ไม่ได้

**แล้ว HDR ล่ะ?** ถ้า Threads ส่งต้นฉบับ HDR มา จะพยายามคงไว้ให้ แต่โพสต์ที่เราตรวจมาเป็นภาพช่วงปกติทั้งหมด เลยไม่อยากให้คาดหวังมาก

**ข้อมูลเข้าสู่ระบบไปอยู่ที่ไหน?** ไม่ได้ไปไหนเลย คุณเข้าสู่ระบบในหน้าของ Threads ภายใน Scriptable โดย OddGlue ไม่มีระบบบัญชีและไม่มีเซิร์ฟเวอร์

**ต่อไปจะเก็บเงินไหม?** ไม่เก็บ

เซฟเฉพาะสิ่งที่คุณมีสิทธิ์เก็บ และให้เกียรติเจ้าของผลงานด้วยนะครับ

---

槿山客 · [@ChinshanKeh](https://github.com/ChinshanKeh)

Released under the [MIT License](LICENSE). Credits: [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md). Build and test notes: [BUILD.md](BUILD.md).

OddGlue Threads is an independent project and is not affiliated with Meta or Threads.
