// Счётчик переходов «Нет в сети». Меняется только блок НАСТРОЙКИ (новая серия -> новые SERIES и URL).
// НАСТРОЙКИ
var SERIES = "santa1";                          // короткое имя текущей серии (попадает в таблицу)
var URL_ = "https://youtu.be/JBETU8D-js8";      // куда ведут все ссылки сейчас
// конец настроек

var FORM = "https://docs.google.com/forms/d/e/1FAIpQLSe82ZAwIX6QChg-hyfd795e9IkeqDIm2nABz3hvjjwFb1SNCg/formResponse";

function nvsGo(platform) {
  var a = document.getElementById("go");
  if (a) a.href = URL_;
  var test = /[?&]test/.test(location.search);   // ?test – проверка: пишет «…-test», серию не открывает
  if (test) platform += "-test";
  var done = false;
  function go() { if (!done && !test) { done = true; location.replace(URL_); } }
  try {
    // один человек – один переход в час (повторные нажатия не считаем)
    var key = "nvs_" + platform + "_" + SERIES, now = Date.now(), last = +localStorage.getItem(key) || 0;
    if (now - last > 3600000) {
      localStorage.setItem(key, String(now));
      var data = new URLSearchParams();
      data.append("entry.1915738165", platform);
      data.append("entry.889258363", SERIES);
      fetch(FORM, { method: "POST", mode: "no-cors", body: data, keepalive: true }).then(go, go);
      setTimeout(go, 1500);
      return;
    }
  } catch (e) {}
  go();
}
