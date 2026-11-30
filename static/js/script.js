
import { createClient } from "https://esm.sh/@anam-ai/js-sdk@4.29.3";

const startButton = document.getElementById("start-avatar");
const statusText = document.getElementById("status");

let anamClient = null;

startButton.addEventListener("click", async () => {

    startButton.disabled = true;
    statusText.textContent = "جاري الاتصال...";

    try {

        // 1. طلب Session Token من FastAPI
        const response = await fetch("/anam/session-token");

        if (!response.ok) {
            throw new Error("فشل الحصول على Session Token");
        }

        const data = await response.json();

        // 2. إنشاء Anam Client
        anamClient = createClient(data.sessionToken);

        // 3. تشغيل الأفاتار داخل عنصر الفيديو
        await anamClient.streamToVideoElement("avatar-video");

        statusText.textContent = "تم الاتصال بنجاح";

    } catch (error) {

        console.error("Anam Error:", error);

        statusText.textContent = "فشل الاتصال: " + error.message;

        startButton.disabled = false;
    }

});
