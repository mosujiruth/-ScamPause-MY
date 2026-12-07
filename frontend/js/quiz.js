(function () {
  "use strict";

  const QUIZ_QUESTIONS = [
  {
    "id": "otp",
    "category": {
      "en": "Credential safety",
      "ms": "Keselamatan kelayakan"
    },
    "question": {
      "en": "A caller claims to be from your bank and asks you to read out the OTP sent to your phone. What should you do?",
      "ms": "Pemanggil mendakwa daripada bank anda dan meminta anda memberikan OTP yang dihantar ke telefon. Apakah tindakan terbaik?"
    },
    "options": [
      {
        "en": "Share it because the caller knows your name.",
        "ms": "Berikannya kerana pemanggil mengetahui nama anda."
      },
      {
        "en": "Share only the first few digits.",
        "ms": "Berikan beberapa digit pertama sahaja."
      },
      {
        "en": "Do not share it. End the call and contact the bank through an official channel.",
        "ms": "Jangan berikannya. Tamatkan panggilan dan hubungi bank melalui saluran rasmi."
      },
      {
        "en": "Send a screenshot of the OTP instead.",
        "ms": "Hantar tangkap layar OTP sebagai gantinya."
      }
    ],
    "correct": 2,
    "explanation": {
      "en": "An OTP is a security credential. Do not disclose it to callers or people in chats, even if they claim to represent a bank. Contact the bank independently using its official app or the number on your card.",
      "ms": "OTP ialah maklumat keselamatan. Jangan dedahkannya kepada pemanggil atau individu dalam sembang, walaupun mereka mendakwa mewakili bank. Hubungi bank secara terus melalui aplikasi rasmi atau nombor pada kad anda."
    }
  },
  {
    "id": "parcel",
    "category": {
      "en": "Suspicious links",
      "ms": "Pautan mencurigakan"
    },
    "question": {
      "en": "You receive an unexpected parcel SMS asking for a small redelivery fee through a shortened link. What is the safest next step?",
      "ms": "Anda menerima SMS bungkusan yang tidak dijangka dan diminta membayar caj penghantaran semula melalui pautan pendek. Apakah langkah paling selamat?"
    },
    "options": [
      {
        "en": "Open the link quickly before it expires.",
        "ms": "Buka pautan dengan segera sebelum tamat tempoh."
      },
      {
        "en": "Check the parcel using the courier's official app or website that you access independently.",
        "ms": "Semak bungkusan melalui aplikasi atau laman web rasmi kurier yang anda akses sendiri."
      },
      {
        "en": "Reply with your full address and identity number.",
        "ms": "Balas dengan alamat penuh dan nombor pengenalan anda."
      },
      {
        "en": "Forward the link to friends to see if it works.",
        "ms": "Majukan pautan kepada rakan untuk melihat sama ada ia berfungsi."
      }
    ],
    "correct": 1,
    "explanation": {
      "en": "Unexpected delivery links can lead to fake payment or data-collection pages. Use the courier's official app or type its known website address yourself, then check the tracking number there.",
      "ms": "Pautan penghantaran yang tidak dijangka boleh membawa kepada halaman pembayaran palsu atau pengumpulan data. Gunakan aplikasi rasmi kurier atau taip alamat laman web yang diketahui sendiri, kemudian semak nombor penjejakan di sana."
    }
  },
  {
    "id": "job-fee",
    "category": {
      "en": "Job scams",
      "ms": "Penipuan pekerjaan"
    },
    "question": {
      "en": "A recruiter offers you a part-time job but says you must pay a registration deposit before an interview. What should you do?",
      "ms": "Seorang perekrut menawarkan kerja sambilan tetapi meminta anda membayar deposit pendaftaran sebelum temu duga. Apakah tindakan terbaik?"
    },
    "options": [
      {
        "en": "Pay a small amount to reserve the position.",
        "ms": "Bayar jumlah kecil untuk menempah jawatan."
      },
      {
        "en": "Send your banking login so the recruiter can verify you.",
        "ms": "Hantar log masuk perbankan supaya perekrut boleh mengesahkan anda."
      },
      {
        "en": "Ask the recruiter to keep the offer secret.",
        "ms": "Minta perekrut merahsiakan tawaran itu."
      },
      {
        "en": "Do not pay. Independently verify the employer and the job through trusted sources.",
        "ms": "Jangan bayar. Sahkan majikan dan pekerjaan melalui sumber yang boleh dipercayai secara bebas."
      }
    ],
    "correct": 3,
    "explanation": {
      "en": "An upfront fee tied to getting a job is a warning sign. Do not transfer money or provide credentials. Verify the company using contact details you find independently.",
      "ms": "Bayaran pendahuluan untuk mendapatkan pekerjaan ialah tanda amaran. Jangan pindahkan wang atau berikan maklumat log masuk. Sahkan syarikat menggunakan maklumat hubungan yang anda cari sendiri."
    }
  },
  {
    "id": "urgency",
    "category": {
      "en": "Manipulation tactics",
      "ms": "Taktik manipulasi"
    },
    "question": {
      "en": "A message says your account will be closed in 10 minutes unless you act immediately. Which tactic is most clearly being used?",
      "ms": "Mesej menyatakan akaun anda akan ditutup dalam 10 minit jika anda tidak bertindak segera. Apakah taktik yang paling jelas digunakan?"
    },
    "options": [
      {
        "en": "Urgency or time pressure",
        "ms": "Desakan segera atau tekanan masa"
      },
      {
        "en": "A normal account update",
        "ms": "Kemas kini akaun biasa"
      },
      {
        "en": "A product review",
        "ms": "Ulasan produk"
      },
      {
        "en": "A delivery confirmation",
        "ms": "Pengesahan penghantaran"
      }
    ],
    "correct": 0,
    "explanation": {
      "en": "A countdown or threat of immediate loss is designed to make you act without checking. Pause and verify the claim through the organisation's official channel.",
      "ms": "Kiraan detik atau ancaman kehilangan serta-merta direka untuk membuat anda bertindak tanpa menyemak. Berhenti seketika dan sahkan dakwaan melalui saluran rasmi organisasi."
    }
  },
  {
    "id": "secrecy",
    "category": {
      "en": "Manipulation tactics",
      "ms": "Taktik manipulasi"
    },
    "question": {
      "en": "Someone tells you not to discuss an investment opportunity with family or friends because it is 'exclusive'. What is the safest response?",
      "ms": "Seseorang meminta anda tidak membincangkan peluang pelaburan dengan keluarga atau rakan kerana ia 'eksklusif'. Apakah tindak balas paling selamat?"
    },
    "options": [
      {
        "en": "Keep quiet and transfer money quickly.",
        "ms": "Berdiam diri dan pindahkan wang dengan segera."
      },
      {
        "en": "Pause and discuss the offer with someone you trust before deciding.",
        "ms": "Berhenti seketika dan bincangkan tawaran itu dengan seseorang yang dipercayai sebelum membuat keputusan."
      },
      {
        "en": "Borrow money to avoid missing out.",
        "ms": "Pinjam wang supaya tidak terlepas peluang."
      },
      {
        "en": "Send your identity documents first.",
        "ms": "Hantar dokumen pengenalan dahulu."
      }
    ],
    "correct": 1,
    "explanation": {
      "en": "Secrecy can isolate a person from advice and independent checks. A genuine opportunity should withstand reasonable questions and verification.",
      "ms": "Kerahsiaan boleh mengasingkan seseorang daripada nasihat dan semakan bebas. Peluang yang sah sepatutnya boleh melalui pertanyaan dan pengesahan yang munasabah."
    }
  },
  {
    "id": "authority",
    "category": {
      "en": "Impersonation",
      "ms": "Penyamaran identiti"
    },
    "question": {
      "en": "A message claims to be from a government department and threatens legal action unless you pay using the number in the message. What should you do?",
      "ms": "Mesej mendakwa daripada jabatan kerajaan dan mengugut tindakan undang-undang melainkan anda membayar melalui nombor dalam mesej. Apakah tindakan terbaik?"
    },
    "options": [
      {
        "en": "Call the number in the message and follow its instructions.",
        "ms": "Hubungi nombor dalam mesej dan ikut arahannya."
      },
      {
        "en": "Pay first and ask questions later.",
        "ms": "Bayar dahulu dan bertanya kemudian."
      },
      {
        "en": "Do not use the contact details in the message; independently contact the department through its official website or published number.",
        "ms": "Jangan gunakan maklumat hubungan dalam mesej; hubungi jabatan itu secara bebas melalui laman web rasmi atau nombor yang diterbitkan."
      },
      {
        "en": "Send the message your bank details.",
        "ms": "Hantar maklumat bank anda kepada penghantar."
      }
    ],
    "correct": 2,
    "explanation": {
      "en": "Scammers may impersonate authorities and use fear to pressure people. Find the department's contact details independently rather than trusting the message.",
      "ms": "Penipu boleh menyamar sebagai pihak berkuasa dan menggunakan ketakutan untuk menekan orang ramai. Cari maklumat hubungan jabatan itu secara bebas dan jangan terus mempercayai mesej tersebut."
    }
  },
  {
    "id": "prize",
    "category": {
      "en": "Unexpected rewards",
      "ms": "Ganjaran tidak dijangka"
    },
    "question": {
      "en": "You are told you have won a prize, but must pay an 'admin fee' before receiving it. What is the safest action?",
      "ms": "Anda diberitahu bahawa anda memenangi hadiah tetapi perlu membayar 'yuran pentadbiran' sebelum menerimanya. Apakah tindakan paling selamat?"
    },
    "options": [
      {
        "en": "Do not pay. Verify the promotion independently and be cautious of unexpected fees.",
        "ms": "Jangan bayar. Sahkan promosi itu secara bebas dan berhati-hati dengan caj yang tidak dijangka."
      },
      {
        "en": "Pay because the prize is worth more.",
        "ms": "Bayar kerana nilai hadiah lebih tinggi."
      },
      {
        "en": "Share your OTP to confirm the prize.",
        "ms": "Kongsi OTP untuk mengesahkan hadiah."
      },
      {
        "en": "Send a photo of your bank card.",
        "ms": "Hantar gambar kad bank anda."
      }
    ],
    "correct": 0,
    "explanation": {
      "en": "Unexpected prizes paired with fees can be a warning sign. Do not pay or provide sensitive details to claim an unverified reward.",
      "ms": "Hadiah yang tidak dijangka bersama caj bayaran boleh menjadi tanda amaran. Jangan bayar atau berikan maklumat sensitif untuk menuntut ganjaran yang belum disahkan."
    }
  },
  {
    "id": "friend-transfer",
    "category": {
      "en": "Payment verification",
      "ms": "Pengesahan pembayaran"
    },
    "question": {
      "en": "A friend messages you from their usual account asking you to transfer money to a new bank account urgently. What should you do first?",
      "ms": "Rakan menghantar mesej daripada akaun biasanya dan meminta anda memindahkan wang ke akaun bank baharu dengan segera. Apakah tindakan pertama?"
    },
    "options": [
      {
        "en": "Transfer immediately because the account is familiar.",
        "ms": "Pindahkan wang segera kerana akaun itu biasa."
      },
      {
        "en": "Ask for their password to confirm their identity.",
        "ms": "Minta kata laluan mereka untuk mengesahkan identiti."
      },
      {
        "en": "Reply only in the same chat.",
        "ms": "Balas hanya dalam sembang yang sama."
      },
      {
        "en": "Call your friend using a number you already have or verify through another trusted channel.",
        "ms": "Telefon rakan menggunakan nombor yang sedia ada atau sahkan melalui saluran dipercayai yang lain."
      }
    ],
    "correct": 3,
    "explanation": {
      "en": "Accounts can be compromised. Confirm unusual payment requests using a separate channel, such as a saved phone number, before transferring money.",
      "ms": "Akaun boleh diceroboh. Sahkan permintaan pembayaran yang luar biasa melalui saluran berasingan, seperti nombor telefon yang telah disimpan, sebelum memindahkan wang."
    }
  },
  {
    "id": "lookalike-url",
    "category": {
      "en": "Suspicious links",
      "ms": "Pautan mencurigakan"
    },
    "question": {
      "en": "A website address looks almost like a bank's official domain but contains an extra character. What should you do?",
      "ms": "Alamat laman web kelihatan hampir sama dengan domain rasmi bank tetapi mempunyai satu aksara tambahan. Apakah tindakan terbaik?"
    },
    "options": [
      {
        "en": "Continue if the page uses the bank's logo.",
        "ms": "Teruskan jika halaman menggunakan logo bank."
      },
      {
        "en": "Close it and access the bank through its official app or a website address you enter yourself.",
        "ms": "Tutup halaman itu dan akses bank melalui aplikasi rasmi atau alamat laman web yang anda taip sendiri."
      },
      {
        "en": "Enter your login details to see whether it works.",
        "ms": "Masukkan maklumat log masuk untuk melihat sama ada ia berfungsi."
      },
      {
        "en": "Share the link publicly.",
        "ms": "Kongsi pautan itu secara terbuka."
      }
    ],
    "correct": 1,
    "explanation": {
      "en": "Lookalike domains can imitate trusted services. A logo or professional design is not proof of authenticity. Navigate independently to the official service.",
      "ms": "Domain yang hampir sama boleh meniru perkhidmatan yang dipercayai. Logo atau reka bentuk profesional bukan bukti kesahihan. Akses perkhidmatan rasmi secara bebas."
    }
  },
  {
    "id": "low-score",
    "category": {
      "en": "Risk assessment",
      "ms": "Penilaian risiko"
    },
    "question": {
      "en": "ScamPause MY gives a message a low-concern result. What does that mean?",
      "ms": "ScamPause MY memberikan keputusan tahap kebimbangan rendah kepada sesuatu mesej. Apakah maksudnya?"
    },
    "options": [
      {
        "en": "The message is guaranteed to be safe.",
        "ms": "Mesej itu dijamin selamat."
      },
      {
        "en": "You can share any information requested.",
        "ms": "Anda boleh berkongsi apa-apa maklumat yang diminta."
      },
      {
        "en": "No strong warning was identified, but you should still verify unusual requests independently.",
        "ms": "Tiada amaran kuat dikenal pasti, tetapi anda masih perlu mengesahkan permintaan luar biasa secara bebas."
      },
      {
        "en": "The sender is definitely genuine.",
        "ms": "Penghantar itu semestinya sah."
      }
    ],
    "correct": 2,
    "explanation": {
      "en": "An automated result is guidance, not proof. A low-concern score cannot guarantee that a message or sender is genuine. Keep checking requests involving money or personal information.",
      "ms": "Keputusan automatik ialah panduan, bukan bukti. Skor kebimbangan rendah tidak menjamin mesej atau penghantar itu sah. Terus semak permintaan yang melibatkan wang atau maklumat peribadi."
    }
  }
];


  function shuffle(items, randomFn) {
    const result = items.slice();
    const rand = typeof randomFn === "function" ? randomFn : Math.random;
    for (let i = result.length - 1; i > 0; i--) {
      const j = Math.floor(rand() * (i + 1));
      [result[i], result[j]] = [result[j], result[i]];
    }
    return result;
  }

  function selectQuestions(bank, count, randomFn) {
    const safeCount = Math.max(1, Math.min(Number(count) || 10, bank.length));
    return shuffle(bank, randomFn).slice(0, safeCount);
  }

  function evaluateAnswer(question, selectedIndex) {
    return Number(selectedIndex) === question.correct;
  }

  function getScoreMessage(score, total, language) {
    const pct = total ? Math.round((score / total) * 100) : 0;
    if (language === "ms") {
      if (pct >= 90) return "Cemerlang! Anda mengenali kebanyakan tanda amaran.";
      if (pct >= 70) return "Bagus! Teruskan mengukuhkan kemahiran pengesanan anda.";
      if (pct >= 50) return "Permulaan yang baik. Semak penerangan dan cuba lagi.";
      return "Terus belajar. Ulang kaji penerangan dan cuba sekali lagi.";
    }
    if (pct >= 90) return "Excellent! You recognised most of the warning signs.";
    if (pct >= 70) return "Good work! Keep strengthening your scam-awareness skills.";
    if (pct >= 50) return "A good start. Review the explanations and try again.";
    return "Keep learning. Review the explanations and give it another try.";
  }

  const QuizEngine = {
    questions: QUIZ_QUESTIONS,
    shuffle,
    selectQuestions,
    evaluateAnswer,
    getScoreMessage
  };
  window.ScamPauseQuiz = QuizEngine;

  function init() {
    const setup = document.getElementById("quiz-setup");
    if (!setup) return;

    const playScreen = document.getElementById("quiz-play");
    const resultScreen = document.getElementById("quiz-results");
    const languageSelect = document.getElementById("quiz-language");
    const startButton = document.getElementById("quiz-start");
    const questionNumber = document.getElementById("question-number");
    const progressText = document.getElementById("quiz-progress-text");
    const progressBar = document.getElementById("quiz-progress-fill");
    const category = document.getElementById("quiz-category");
    const questionText = document.getElementById("quiz-question");
    const optionsBox = document.getElementById("quiz-options");
    const feedback = document.getElementById("quiz-feedback");
    const feedbackTitle = document.getElementById("feedback-title");
    const feedbackText = document.getElementById("feedback-text");
    const nextButton = document.getElementById("quiz-next");
    const finalScore = document.getElementById("final-score");
    const finalTotal = document.getElementById("final-total");
    const finalPercent = document.getElementById("final-percent");
    const finalMessage = document.getElementById("final-message");
    const reviewList = document.getElementById("quiz-review");
    const retryButton = document.getElementById("quiz-retry");

    let language = "en";
    let questions = [];
    let currentIndex = 0;
    let score = 0;
    let answers = [];

    function textFor(value) {
      return value && value[language] ? value[language] : (value && value.en) || "";
    }

    function setText(id, value) {
      const node = document.getElementById(id);
      if (node) node.textContent = value;
    }

    function renderQuestion() {
      const q = questions[currentIndex];
      if (!q) return;
      const total = questions.length;
      const progress = Math.round((currentIndex / total) * 100);
      questionNumber.textContent = (currentIndex + 1) + " / " + total;
      progressText.textContent = language === "ms"
        ? "Soalan " + (currentIndex + 1) + " daripada " + total
        : "Question " + (currentIndex + 1) + " of " + total;
      progressBar.style.width = progress + "%";
      category.textContent = textFor(q.category);
      questionText.textContent = textFor(q.question);
      optionsBox.replaceChildren();
      feedback.hidden = true;
      nextButton.hidden = true;

      textForArray(q.options).forEach((optionText, index) => {
        const button = document.createElement("button");
        button.type = "button";
        button.className = "quiz-option";
        button.textContent = String.fromCharCode(65 + index) + ". " + optionText;
        button.addEventListener("click", () => chooseAnswer(index));
        optionsBox.appendChild(button);
      });
    }

    function textForArray(options) {
      return options.map(textFor);
    }

    function chooseAnswer(selectedIndex) {
      const q = questions[currentIndex];
      if (answers[currentIndex]) return;
      const correct = evaluateAnswer(q, selectedIndex);
      if (correct) score += 1;
      answers[currentIndex] = { selected: selectedIndex, correct };
      const buttons = Array.from(optionsBox.querySelectorAll("button"));
      buttons.forEach((button, index) => {
        button.disabled = true;
        if (index === q.correct) button.classList.add("is-correct");
        if (index === selectedIndex && !correct) button.classList.add("is-wrong");
      });
      feedback.hidden = false;
      feedback.classList.toggle("feedback-correct", correct);
      feedback.classList.toggle("feedback-wrong", !correct);
      feedbackTitle.textContent = correct
        ? (language === "ms" ? "Betul!" : "Correct!")
        : (language === "ms" ? "Belum tepat" : "Not quite");
      feedbackText.textContent = textFor(q.explanation);
      nextButton.hidden = false;
      nextButton.textContent = currentIndex === questions.length - 1
        ? (language === "ms" ? "Lihat keputusan" : "View results")
        : (language === "ms" ? "Soalan seterusnya" : "Next question");
      progressBar.style.width = Math.round(((currentIndex + 1) / questions.length) * 100) + "%";
    }

    function renderResults() {
      setup.hidden = true;
      playScreen.hidden = true;
      resultScreen.hidden = false;
      finalScore.textContent = String(score);
      finalTotal.textContent = String(questions.length);
      const percent = Math.round((score / questions.length) * 100);
      finalPercent.textContent = percent + "%";
      finalMessage.textContent = getScoreMessage(score, questions.length, language);
      reviewList.replaceChildren();

      questions.forEach((q, index) => {
        const answer = answers[index];
        const article = document.createElement("article");
        article.className = "quiz-review-item";
        const heading = document.createElement("h3");
        heading.textContent = (index + 1) + ". " + textFor(q.question);
        const outcome = document.createElement("p");
        outcome.className = answer.correct ? "review-correct" : "review-wrong";
        outcome.textContent = answer.correct
          ? (language === "ms" ? "Jawapan anda betul." : "Your answer was correct.")
          : (language === "ms" ? "Jawapan anda belum tepat." : "Your answer was not correct.");
        const correct = document.createElement("p");
        correct.textContent = (language === "ms" ? "Jawapan betul: " : "Correct answer: ") + textFor(q.options[q.correct]);
        const explanation = document.createElement("p");
        explanation.className = "review-explanation";
        explanation.textContent = textFor(q.explanation);
        article.append(heading, outcome, correct, explanation);
        reviewList.appendChild(article);
      });
      resultScreen.scrollIntoView({ behavior: "smooth", block: "start" });
    }

    function startQuiz() {
      language = languageSelect.value === "ms" ? "ms" : "en";
      questions = selectQuestions(QUIZ_QUESTIONS, 10);
      currentIndex = 0;
      score = 0;
      answers = [];
      setup.hidden = true;
      resultScreen.hidden = true;
      playScreen.hidden = false;
      renderQuestion();
      playScreen.scrollIntoView({ behavior: "smooth", block: "start" });
    }

    function nextQuestion() {
      if (!answers[currentIndex]) return;
      if (currentIndex >= questions.length - 1) {
        renderResults();
      } else {
        currentIndex += 1;
        renderQuestion();
      }
    }

    startButton.addEventListener("click", startQuiz);
    nextButton.addEventListener("click", nextQuestion);
    retryButton.addEventListener("click", () => {
      resultScreen.hidden = true;
      setup.hidden = false;
      setup.scrollIntoView({ behavior: "smooth", block: "start" });
    });
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})();
