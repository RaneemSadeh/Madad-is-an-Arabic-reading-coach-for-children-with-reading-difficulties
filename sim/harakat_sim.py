"""
محاكاة «الأطفال الافتراضيين» لمشروع حَرَكة
=============================================

ماذا تختبر؟
  منطق النظام فقط: سلّم الحركات، والمراجعة المتباعدة، واختيار التمارين،
  وقواعد القرار (تقدّم / إحالة / التزام منخفض)، وأثر دقة محرك الاستماع.

ماذا لا تختبر؟
  - أصوات الأطفال الحقيقية ولا دقة التعرف على الكلام الفعلية.
  - هل يتحسن الأطفال الحقيقيون فعلًا. نموذج التعلّم هنا افتراضات قابلة للتعديل.

الفكرة الأساسية: في المحاكاة نعرف «الحقيقة» (هل أخطأ الطفل فعلًا)،
والنظام لا يرى إلا ما يكتشفه محرك الاستماع، وهو غير كامل.
فنقارن ما يظنه النظام بما حدث فعلًا.

التشغيل:
  pip install numpy matplotlib
  (إذا كانت نسخة matplotlib أقدم من 3.11: pip install arabic-reshaper python-bidi)
  ضع مجلد fonts بجانب الملف (فيه خط Noto Sans Arabic) ليظهر العربي في الرسوم
  python harakat_sim.py
  النتائج تُحفظ في مجلد results
"""

import random
from dataclasses import dataclass, field

import numpy as np

# ---------------------------------------------------------------------------
# 1) الإعدادات العامة — غيّرها كما تشاء
# ---------------------------------------------------------------------------

DAYS = 56                     # 8 أسابيع
SCHOOL_DAYS = {0, 1, 2, 3, 4} # الأحد–الخميس (اليوم 0 = أحد)
WORDS_PER_SESSION = 15
MAX_REVIEWS_PER_SESSION = 8
BENCHMARK_EVERY = 14          # قياس كل أسبوعين
BENCHMARK_WORDS = 60          # 40 كلمة كانت تعطي تذبذبًا يسبب قرارات خاطئة
N_WORDS = 400                 # حجم بنك الكلمات
RUNS = 300                    # عدد مرات تكرار كل تجربة (لحساب المتوسط والتذبذب)

FEATURES = {
    "haraka":  "الحركات القصيرة",
    "sukun":   "السكون",
    "shadda":  "الشدّة",
    "dots":    "الحروف المنقوطة",
    "similar": "الأصوات المتقاربة",
    "long":    "المدود",
}
VOWEL_FEATURES = {"haraka", "sukun", "shadda"}   # تتأثر بقوة بكمية التشكيل

# درجات سلّم الحركات: 1 تشكيل كامل ... 4 بدون تشكيل
LEVELS = {1: "تشكيل كامل", 2: "المواضع الصعبة", 3: "ما يميّز المعنى", 4: "بدون تشكيل"}
# كم تصعب القراءة في كل درجة (افتراض): بدون تشكيل أصعب
LEVEL_DIFFICULTY = {1: 0.55, 2: 0.75, 3: 0.95, 4: 1.25}
# افتراض: التدرّب بتشكيل أقل يبني استقلالية أكثر. عدّله أو اجعله كله 1.0 لإلغائه
LEVEL_TRANSFER = {1: 0.9, 2: 1.0, 3: 1.1, 4: 1.2}
STREAK_TO_FADE = 3            # 3 قراءات صحيحة في 3 أيام مختلفة → درجة تشكيل أقل
INTERVALS = [1, 3, 7, 14]     # مواعيد المراجعة المتباعدة (أيام)
FORGET_PER_DAY = 0.004

# قواعد القرار في نهاية الدورة (يراها المعلم)
# ملاحظة: النسخة الأولى كانت «أقل من 10 نقاط تحسن = إحالة» فقط، والمحاكاة كشفت
# أنها تحيل القارئ الجيد خطأً (لا مجال عنده للتحسن)، فأضفنا شرط «وصل للهدف».
MIN_ADHERENCE = 0.5           # أقل من نصف الجلسات = التزام منخفض
TARGET_ACCURACY = 90          # دقة 90% أو أكثر بدون تشكيل = وصل للهدف
MIN_GAIN_POINTS = 10          # تحت الهدف وتحسّن أقل من 10 نقاط = إحالة
CYCLES_AHEAD = 2              # أو: بنفس السرعة لن يصل للهدف خلال دورتين أخريين = إحالة
# (الشرط الأخير أُضيف لأن المحاكاة كشفت أن طفلة لا تستجيب كانت تتحسن 15 نقطة
#  فتنجو من الإحالة، مع أنها ما زالت عند 48% فقط)


# ---------------------------------------------------------------------------
# 2) محرك الاستماع (غير كامل) — هذا ما ستقيسه لاحقًا على تسجيلات حقيقية
# ---------------------------------------------------------------------------

@dataclass
class Detector:
    name: str
    sensitivity: dict          # احتمال اكتشاف خطأ حقيقي حسب نوعه
    false_alarm: float         # احتمال أن يقول «أخطأت» لكلمة صحيحة
    dialect_aware: bool        # هل يميّز نطق اللهجة عن الخطأ؟
    dialect_flag_rate: float = 0.6  # إن لم يكن يميّز: كم مرة يعدّ اللهجة خطأ

DETECTORS = {
    "perfect": Detector("مثالي (للمقارنة فقط)",
                        {f: 1.0 for f in FEATURES}, 0.0, True),
    "good": Detector("جيد",
                     {"haraka": .80, "sukun": .80, "shadda": .85,
                      "dots": .90, "similar": .75, "long": .90}, .04, True),
    "weak": Detector("ضعيف",
                     {"haraka": .55, "sukun": .55, "shadda": .65,
                      "dots": .80, "similar": .55, "long": .80}, .12, True),
    "no_dialect": Detector("جيد لكن لا يميّز اللهجة",
                           {"haraka": .80, "sukun": .80, "shadda": .85,
                            "dots": .90, "similar": .75, "long": .90}, .04, False),
}


# ---------------------------------------------------------------------------
# 3) الأطفال الافتراضيون
# ---------------------------------------------------------------------------

@dataclass
class Profile:
    key: str
    name: str
    description: str
    base_error: dict           # احتمال الخطأ في كل نوع قبل أي إتقان
    start_mastery: float
    learn_rate: float
    adherence: float           # احتمال أن يعمل الجلسة في يوم مدرسي
    dialect_rate: float        # كم كلمة يقرؤها بنطق لهجي (ليس خطأ)
    expected: str              # القرار الذي «يجب» أن يصل إليه النظام

def _err(**kw):
    d = {f: 0.15 for f in FEATURES}
    d.update(kw)
    return d

PROFILES = [
    Profile("sara", "سارة", "تخلط بين الحروف المنقوطة، ملتزمة",
            _err(dots=.45, haraka=.20), .30, .060, .90, .05, "تقدّم أو وصل للهدف"),
    Profile("omar", "عمر", "صعوبة في الحركات والسكون، يلتزم أحيانًا",
            _err(haraka=.45, sukun=.50, shadda=.40), .25, .050, .65, .05, "تقدّم"),
    Profile("layan", "ليان", "صعوبة شديدة ولا تستجيب للتدريب، ملتزمة",
            {f: .55 for f in FEATURES}, .15, .004, .90, .05, "إحالة"),
    Profile("yousef", "يوسف", "قارئ عادي بلهجة قوية",
            {f: .10 for f in FEATURES}, .65, .060, .90, .30, "وصل للهدف"),
    Profile("maryam", "مريم", "صعوبة متوسطة، التزام قليل",
            {f: .35 for f in FEATURES}, .25, .050, .35, .05, "التزام منخفض"),
]


# ---------------------------------------------------------------------------
# 4) بنك الكلمات
# ---------------------------------------------------------------------------

def make_word_bank(rng):
    """كل كلمة فيها حركات قصيرة، وقد يكون فيها 0–2 تحديات أخرى."""
    others = [f for f in FEATURES if f != "haraka"]
    bank = []
    for _ in range(N_WORDS):
        k = rng.choices([0, 1, 2], weights=[3, 5, 2])[0]
        bank.append(frozenset({"haraka", *rng.sample(others, k)}))
    return bank


# ---------------------------------------------------------------------------
# 5) الطفل والنظام
# ---------------------------------------------------------------------------

class Child:
    def __init__(self, profile, rng):
        self.p = profile
        self.rng = rng
        self.mastery = {f: profile.start_mastery for f in FEATURES}

    def feature_error_prob(self, f, level):
        diff = LEVEL_DIFFICULTY[level]
        if f not in VOWEL_FEATURES:            # التشكيل يؤثر قليلًا على غير الحركات
            diff = 1 + (diff - 1) * 0.3
        return min(0.95, self.p.base_error[f] * (1 - self.mastery[f]) * diff)

    def read(self, word, level):
        """يرجع (الأخطاء الحقيقية، هل نطق بلهجة)."""
        errors = {f for f in word if self.rng.random() < self.feature_error_prob(f, level)}
        dialect = self.rng.random() < self.p.dialect_rate
        return errors, dialect

    def learn(self, word, level, true_errors, detected_errors):
        lr = self.p.learn_rate * LEVEL_TRANSFER[level]
        for f in word:
            if f in true_errors and f in detected_errors:
                self.mastery[f] += lr * (1 - self.mastery[f])          # تصحيح مفيد
            elif f not in true_errors:
                self.mastery[f] += lr * 0.25 * (1 - self.mastery[f])   # تدريب عادي
            # خطأ لم يُكتشف: لا تعلّم

    def forget(self):
        for f in self.mastery:
            self.mastery[f] -= FORGET_PER_DAY * self.mastery[f]


def detect(detector, rng, word, true_errors, dialect):
    """ما يراه النظام. يرجع مجموعة الأخطاء المكتشفة (قد تكون خاطئة)."""
    found = {f for f in true_errors if rng.random() < detector.sensitivity[f]}
    false_alarm = False
    if not true_errors and rng.random() < detector.false_alarm:
        found.add(rng.choice(sorted(word)))
        false_alarm = True
    if dialect and not detector.dialect_aware and rng.random() < detector.dialect_flag_rate:
        if not true_errors:
            false_alarm = True
        found.add(rng.choice([f for f in ("similar", "haraka") if f in word] or ["haraka"]))
    return found, false_alarm


@dataclass
class WordState:
    level: int = 1
    streak_days: int = 0
    last_correct_day: int = -1
    interval_idx: int = 0
    due: int = 0


class System:
    """منطق حَرَكة: السلّم، المراجعة، اختيار التمارين، والتقدير."""

    def __init__(self, bank, detector, rng):
        self.bank = bank
        self.det = detector
        self.rng = rng
        self.states = {}                                 # word index → WordState
        self.seen = {f: 1.0 for f in FEATURES}           # تقدير النظام لنقاط الضعف
        self.flagged = {f: 0.3 for f in FEATURES}
        self.false_alarms = 0
        self.attempts = 0

    def weakest_feature(self):
        return max(FEATURES, key=lambda f: self.flagged[f] / self.seen[f])

    def plan_session(self, day):
        due = sorted((i for i, s in self.states.items() if s.due <= day),
                     key=lambda i: self.states[i].due)[:MAX_REVIEWS_PER_SESSION]
        plan = list(due)
        target = self.weakest_feature()
        fresh = [i for i in range(len(self.bank)) if i not in self.states]
        self.rng.shuffle(fresh)
        fresh.sort(key=lambda i: target not in self.bank[i])  # كلمات النمط الأضعف أولًا
        for i in fresh:
            if len(plan) >= WORDS_PER_SESSION:
                break
            self.states[i] = WordState(due=day)
            plan.append(i)
        return plan

    def run_session(self, child, day):
        for i in self.plan_session(day):
            word, st = self.bank[i], self.states[i]
            true_err, dialect = child.read(word, st.level)
            found, fa = detect(self.det, self.rng, word, true_err, dialect)
            self.attempts += 1
            self.false_alarms += fa
            for f in word:
                self.seen[f] += 1
                self.flagged[f] += f in found
            child.learn(word, st.level, true_err, found)
            if found:                                    # النظام يظن أنه أخطأ
                st.level = max(1, st.level - 1)          # تشكيل أكثر
                st.streak_days = 0
                st.interval_idx = 0
            else:
                if st.last_correct_day != day:
                    st.streak_days += 1
                    st.last_correct_day = day
                if st.streak_days >= STREAK_TO_FADE and st.level < 4:
                    st.level += 1                         # تشكيل أقل
                    st.streak_days = 0
                st.interval_idx = min(st.interval_idx + 1, len(INTERVALS) - 1)
            st.due = day + INTERVALS[st.interval_idx]

    def level_share(self):
        if not self.states:
            return {l: 0 for l in LEVELS}
        n = len(self.states)
        return {l: sum(s.level == l for s in self.states.values()) / n for l in LEVELS}


def benchmark(child, system, bank, rng, level):
    """قياس كل أسبوعين على كلمات عشوائية: الدقة الحقيقية والدقة كما يراها النظام."""
    idx = rng.sample(range(len(bank)), BENCHMARK_WORDS)
    true_ok = seen_ok = 0
    for i in idx:
        err, dialect = child.read(bank[i], level)
        found, _ = detect(system.det, rng, bank[i], err, dialect)
        true_ok += not err
        seen_ok += not found
    return 100 * true_ok / BENCHMARK_WORDS, 100 * seen_ok / BENCHMARK_WORDS


# ---------------------------------------------------------------------------
# 6) تشغيل دورة كاملة لطفل واحد
# ---------------------------------------------------------------------------

def run_cycle(profile, detector, seed):
    rng = random.Random(seed)
    bank = make_word_bank(rng)
    child, system = Child(profile, rng), System(bank, detector, rng)
    out = {"week": [], "true_bare": [], "seen_bare": [], "true_full": []}
    planned = done = 0
    for day in range(DAYS + 1):
        if day % BENCHMARK_EVERY == 0:
            tb, sb = benchmark(child, system, bank, rng, 4)
            tf, _ = benchmark(child, system, bank, rng, 1)
            out["week"].append(day // 7)
            out["true_bare"].append(tb)
            out["seen_bare"].append(sb)
            out["true_full"].append(tf)
        if day == DAYS:
            break
        if day % 7 in SCHOOL_DAYS:
            planned += 1
            if rng.random() < profile.adherence:
                done += 1
                system.run_session(child, day)
        child.forget()

    adherence = done / planned
    seen_gain = out["seen_bare"][-1] - out["seen_bare"][0]
    if adherence < MIN_ADHERENCE:
        decision = "التزام منخفض"
    elif out["seen_bare"][-1] >= TARGET_ACCURACY:
        decision = "وصل للهدف"
    elif (seen_gain < MIN_GAIN_POINTS or
          TARGET_ACCURACY - out["seen_bare"][-1] > CYCLES_AHEAD * seen_gain):
        decision = "إحالة"
    else:
        decision = "تقدّم"
    out.update(adherence=adherence, decision=decision,
               false_alarm_rate=system.false_alarms / max(1, system.attempts),
               level_share=system.level_share())
    return out


def run_many(profile, detector, runs=RUNS, seed0=0):
    return [run_cycle(profile, detector, seed0 + r) for r in range(runs)]


# ---------------------------------------------------------------------------
# 7) معنى التنبيهات في صف حقيقي (حساب، لا يحتاج أطفالًا افتراضيين)
# ---------------------------------------------------------------------------

def ppv(sensitivity, specificity, prevalence):
    """من كل الأطفال الذين ينبّه عليهم النظام، كم واحدًا عنده مؤشرات فعلًا؟"""
    tp = sensitivity * prevalence
    fp = (1 - specificity) * (1 - prevalence)
    return tp / (tp + fp)


# ---------------------------------------------------------------------------
# 8) التجارب والرسوم
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    import os
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    # matplotlib 3.11 وما بعده يرسم العربية بنفسه. النسخ الأقدم تحتاج
    # arabic-reshaper و python-bidi لتتصل الحروف وتظهر من اليمين لليسار
    _mpl = tuple(int(x) for x in matplotlib.__version__.split(".")[:2])
    if _mpl >= (3, 11):
        def ar(s):
            return s
    else:
        import arabic_reshaper
        from bidi.algorithm import get_display

        def ar(s):
            return get_display(arabic_reshaper.reshape(s))

    OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")
    os.makedirs(OUT, exist_ok=True)
    COLORS = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4"]
    INK, MUTED, GRID, SURF = "#0b0b0b", "#52514e", "#e6e5e0", "#fcfcfb"
    # خط عربي (مجلد fonts بجانب الملف). إن لم يوجد، تظهر الحروف العربية غير متصلة
    from matplotlib import font_manager
    font_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts")
    families = ["DejaVu Sans"]
    if os.path.isdir(font_dir):
        for fn in os.listdir(font_dir):
            if fn.endswith(".ttf"):
                font_manager.fontManager.addfont(os.path.join(font_dir, fn))
        families = ["Noto Sans Arabic", "DejaVu Sans"]
    plt.rcParams.update({"font.family": families, "font.size": 11,
                         "axes.edgecolor": GRID, "axes.labelcolor": MUTED,
                         "xtick.color": MUTED, "ytick.color": MUTED,
                         "figure.facecolor": SURF, "axes.facecolor": SURF})

    lines = ["# نتائج محاكاة الأطفال الافتراضيين\n",
             f"كل رقم = متوسط {RUNS} دورة من 8 أسابيع. الدقة = نسبة الكلمات المقروءة بدون أي خطأ.\n"]

    # --- التجربة أ: خمسة أطفال، محرك استماع «جيد» ---
    good = DETECTORS["good"]
    fig, ax = plt.subplots(figsize=(9, 5.2), dpi=200)
    lines.append("\n## التجربة أ: خمسة أطفال مع محرك استماع جيد\n")
    lines.append("| الطفل | الدقة بدون تشكيل: البداية → النهاية | كما يراها النظام | الالتزام | قرار النظام (نسبة الدورات) | المتوقع |")
    lines.append("|---|---|---|---|---|---|")
    end_labels = []
    for color, prof in zip(COLORS, PROFILES):
        res = run_many(prof, good)
        tb = np.array([r["true_bare"] for r in res])
        sb = np.array([r["seen_bare"] for r in res])
        weeks = res[0]["week"]
        mean, lo, hi = tb.mean(0), np.percentile(tb, 10, 0), np.percentile(tb, 90, 0)
        ax.fill_between(weeks, lo, hi, color=color, alpha=0.12, linewidth=0)
        ax.plot(weeks, mean, color=color, linewidth=2, marker="o", markersize=5,
                label=ar(f"{prof.name}: {prof.description}"))
        end_labels.append((mean[-1], prof.name))
        decisions = {}
        for r in res:
            decisions[r["decision"]] = decisions.get(r["decision"], 0) + 1
        dec = "، ".join(f"{k} {100*v/len(res):.0f}%" for k, v in
                        sorted(decisions.items(), key=lambda kv: -kv[1]))
        adh = np.mean([r["adherence"] for r in res])
        lines.append(f"| {prof.name} | {mean[0]:.0f}% → {mean[-1]:.0f}% | "
                     f"{sb.mean(0)[0]:.0f}% → {sb.mean(0)[-1]:.0f}% | {100*adh:.0f}% | {dec} | {prof.expected} |")
    # أسماء في نهاية الخطوط، مع إبعاد المتقاربة عن بعضها
    end_labels.sort(reverse=True)
    placed = []
    for y, name in end_labels:
        if placed and placed[-1] - y < 5:
            y = placed[-1] - 5
        placed.append(y)
        ax.text(weeks[-1] + 0.15, y, ar(name), va="center", ha="left", color=INK, fontsize=10)
    ax.set_xlim(weeks[0] - 0.3, weeks[-1] + 0.9)
    ax.set_xticks(weeks)
    ax.set_xticklabels([ar(f"أسبوع {w}") for w in weeks])
    ax.set_ylabel(ar("الدقة في نص بدون تشكيل (%)"))
    ax.set_ylim(0, 100)
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_title(ar("تقدّم الأطفال الافتراضيين خلال 8 أسابيع (المتوسط ونطاق 80% من الدورات)"),
                 color=INK, fontsize=12, loc="right")
    ax.legend(loc="lower right", frameon=False, fontsize=9, ncol=2)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "1_progress_by_child.png"))
    plt.close(fig)

    # --- التجربة ب: أثر دقة محرك الاستماع ---
    lines.append("\n## التجربة ب: ماذا لو كان محرك الاستماع أضعف؟\n")
    lines.append("المتوسط على سارة وعمر (طفلان يُتوقع أن يتقدما)، ويوسف (قارئ عادي بلهجة قوية).\n")
    lines.append("| محرك الاستماع | تحسّن سارة وعمر (نقاط) | تنبيهات خاطئة لكل 100 كلمة (سارة وعمر) | يوسف: تنبيهات خاطئة لكل 100 كلمة | يوسف: نسبة إحالته خطأً |")
    lines.append("|---|---|---|---|---|")
    gains, names, fa_kids, fa_yousef = [], [], [], []
    for key in ["perfect", "good", "weak", "no_dialect"]:
        det = DETECTORS[key]
        g, fa = [], []
        for prof in PROFILES[:2]:
            for r in run_many(prof, det, seed0=1000):
                g.append(r["true_bare"][-1] - r["true_bare"][0])
                fa.append(r["false_alarm_rate"])
        y = run_many(PROFILES[3], det, seed0=2000)
        y_fa = np.mean([r["false_alarm_rate"] for r in y])
        y_ref = np.mean([r["decision"] == "إحالة" for r in y])
        gains.append(np.mean(g))
        names.append(det.name)
        fa_kids.append(100 * np.mean(fa))
        fa_yousef.append(100 * y_fa)
        lines.append(f"| {det.name} | {np.mean(g):.1f} | {100*np.mean(fa):.1f} | {100*y_fa:.1f} | {100*y_ref:.0f}% |")

    fig, ax = plt.subplots(figsize=(8.5, 4.6), dpi=200)
    ypos = np.arange(len(names))[::-1] * 1.0
    h = 0.36
    series = [(fa_kids, COLORS[0], "سارة وعمر"), (fa_yousef, COLORS[1], "يوسف (لهجة قوية)")]
    for k, (vals, c, lab) in enumerate(series):
        yy = ypos + (h / 2 + 0.02) * (1 if k == 0 else -1)
        ax.barh(yy, vals, color=c, height=h, label=ar(lab))
        for y1, v in zip(yy, vals):
            ax.text(v + 0.3, y1, f"{v:.1f}", va="center", color=INK, fontsize=9)
    ax.set_yticks(ypos)
    ax.set_yticklabels([ar(n) for n in names])
    ax.set_xlabel(ar("تنبيهات خاطئة لكل 100 كلمة مقروءة صحيحة أو بلهجة"))
    ax.grid(axis="x", color=GRID, linewidth=0.8)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(loc="upper right", frameon=False, fontsize=9)
    ax.set_title(ar("محرك لا يميّز اللهجة يخطّئ يوسف 5 أضعاف: هنا تظهر قيمة «لهجتي»"),
                 color=INK, fontsize=12, loc="right")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "2_detector_quality.png"))
    plt.close(fig)

    # --- التجربة ج: معنى التنبيه في الصف ---
    prevs = np.linspace(0.02, 0.20, 37)
    settings = [(.85, .90, "اكتشاف 85%، خطأ مع 10% من الباقين"),
                (.85, .95, "اكتشاف 85%، خطأ مع 5% من الباقين")]
    fig, ax = plt.subplots(figsize=(8, 4.4), dpi=200)
    lines.append("\n## التجربة ج: من كل الأطفال الذين ينبّه عليهم النظام، كم واحدًا عنده مؤشرات فعلًا؟\n")
    lines.append("| نسبة عسر القراءة في الصف | " + " | ".join(s[2] for s in settings) + " |")
    lines.append("|---|" + "---|" * len(settings))
    for c, (se, sp, label) in zip(COLORS, settings):
        ax.plot(100 * prevs, [100 * ppv(se, sp, p) for p in prevs], color=c,
                linewidth=2, label=ar(label))
    for p in [0.03, 0.05, 0.07, 0.10, 0.15]:
        lines.append(f"| {100*p:.0f}% | " + " | ".join(f"{100*ppv(se, sp, p):.0f}%" for se, sp, _ in settings) + " |")
    ax.set_xlabel(ar("نسبة الأطفال الذين عندهم عسر قراءة في الصف (%)"))
    ax.set_ylabel(ar("من التنبيهات صحيحة (%)"))
    ax.set_ylim(0, 100)
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(loc="lower right", frameon=False, fontsize=9)
    ax.set_title(ar("حتى نظام دقيق يعطي تنبيهات خاطئة كثيرة: لذلك «مؤشرات» لا «تشخيص»"),
                 color=INK, fontsize=12, loc="right")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "3_alerts_in_class.png"))
    plt.close(fig)

    lines += ["\n## ملاحظات مهمة لقراءة النتائج\n",
              "- كل الأرقام ناتجة عن افتراضات في أعلى الملف (سرعة التعلم، صعوبة كل درجة، النسيان). "
              "غيّرها مع أخصائي، ولا تعرضها كنتائج على أطفال حقيقيين.",
              "- في هذا النموذج، دقة محرك الاستماع لا تغيّر كثيرًا مقدار التعلم، لأننا افترضنا أن الطفل "
              "يتعلم أيضًا من التدريب العادي. أثرها الواضح هنا على التنبيهات الخاطئة وعلى القرارات.",
              "- قاعدة «أقل من 10 نقاط تحسن = إحالة» وحدها كانت تحيل القارئ الجيد خطأً، ولا تحيل الطفل "
              "الذي لا يستجيب. أضفنا شرط «وصل للهدف» وشرط «سرعة التقدم».",
              "- حتى بعد التعديل، تفوت الإحالة ليان في حوالي 30% من الدورات بسبب تذبذب القياس. "
              "الأفضل أن تُبنى الإحالة على قياسين متتاليين، لا على قياس واحد."]
    with open(os.path.join(OUT, "results.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    print("\n".join(lines))
