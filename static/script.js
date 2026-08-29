// ============================================================
// GLOBAL DATA
// ============================================================

let lastPrediction = null;

let history =
    JSON.parse(
        localStorage.getItem(
            "studentPredictionHistory"
        ) || "[]"
    );


const analyticsData =
    JSON.parse(
        document.getElementById(
            "analytics-data"
        )?.textContent || "{}"
    );


// ============================================================
// NAVIGATION
// ============================================================

const navItems =
    document.querySelectorAll(
        ".nav-item"
    );


const sections =
    document.querySelectorAll(
        ".section"
    );


const pageTitle =
    document.getElementById(
        "pageTitle"
    );


const titles = {

    dashboard:
        "Student Performance Dashboard",

    prediction:
        "Student Performance Prediction",

    history:
        "Prediction History",

    analytics:
        "Student Dataset Analytics",

    model:
        "Machine Learning Model",

    about:
        "About StudentAI"

};


function openSection(sectionName) {

    navItems.forEach(
        item => {

            item.classList.toggle(
                "active",
                item.dataset.section ===
                sectionName
            );

        }
    );


    sections.forEach(
        section => {

            section.classList.toggle(
                "active-section",
                section.id === sectionName
            );

        }
    );


    pageTitle.textContent =
        titles[sectionName];


    if (
        sectionName ===
        "history"
    ) {

        renderHistory();

    }


    if (
        sectionName ===
        "analytics"
    ) {

        setTimeout(
            initializeCharts,
            100
        );

    }


    window.scrollTo({
        top: 0,
        behavior: "smooth"
    });

}


navItems.forEach(
    item => {

        item.addEventListener(
            "click",
            () => {

                openSection(
                    item.dataset.section
                );

            }
        );

    }
);


// ============================================================
// PREDICTION FORM
// ============================================================

const form =
    document.getElementById(
        "predictionForm"
    );


const predictButton =
    document.getElementById(
        "predictButton"
    );


const buttonText =
    document.getElementById(
        "buttonText"
    );


const loadingText =
    document.getElementById(
        "loadingText"
    );


const resultEmpty =
    document.getElementById(
        "resultEmpty"
    );


const resultContent =
    document.getElementById(
        "resultContent"
    );


const predictionScore =
    document.getElementById(
        "predictionScore"
    );


const performanceBadge =
    document.getElementById(
        "performanceBadge"
    );


const resultMessage =
    document.getElementById(
        "resultMessage"
    );


const errorBox =
    document.getElementById(
        "errorBox"
    );


form.addEventListener(
    "submit",
    async function(event) {

        event.preventDefault();


        errorBox.classList.add(
            "hidden"
        );


        predictButton.disabled =
            true;


        buttonText.classList.add(
            "hidden"
        );


        loadingText.classList.remove(
            "hidden"
        );


        const formData =
            new FormData(form);


        const data = {};


        formData.forEach(
            (value, key) => {

                data[key] = value;

            }
        );


        try {

            const response =
                await fetch(
                    "/predict",
                    {

                        method: "POST",

                        headers: {

                            "Content-Type":
                                "application/json"

                        },

                        body:
                            JSON.stringify(
                                data
                            )

                    }
                );


            const result =
                await response.json();


            if (
                !response.ok ||
                !result.success
            ) {

                throw new Error(
                    result.error ||
                    "Prediction failed."
                );

            }


            // Store result

            lastPrediction = {

                score:
                    result.prediction,

                performance:
                    result.performance,

                recommendations:
                    result.recommendations,

                factors:
                    result.factors,

                inputs:
                    data,

                date:
                    new Date().toLocaleString()

            };


            // Display score

            predictionScore.textContent =
                result.prediction;


            performanceBadge.textContent =
                result.performance;


            // Message

            if (
                result.prediction >= 90
            ) {

                resultMessage.textContent =
                    "Excellent predicted performance. The student is expected to achieve a very strong examination result.";

            }

            else if (
                result.prediction >= 80
            ) {

                resultMessage.textContent =
                    "Very good predicted performance. The student is expected to perform strongly.";

            }

            else if (
                result.prediction >= 70
            ) {

                resultMessage.textContent =
                    "Good predicted performance. The student shows a positive expected academic outcome.";

            }

            else if (
                result.prediction >= 60
            ) {

                resultMessage.textContent =
                    "Average predicted performance. Additional academic support could improve the expected outcome.";

            }

            else {

                resultMessage.textContent =
                    "The prediction indicates that additional study support may be beneficial.";

            }


            // Factors

            renderFactors(
                result.factors
            );


            // Recommendations

            renderRecommendations(
                result.recommendations
            );


            // Show result

            resultEmpty.classList.add(
                "hidden"
            );

            resultContent.classList.remove(
                "hidden"
            );


            // Save history

            savePrediction(
                lastPrediction
            );


        }

        catch (error) {

            console.error(
                error
            );


            errorBox.textContent =
                "Prediction Error: " +
                error.message;


            errorBox.classList.remove(
                "hidden"
            );

        }


        predictButton.disabled =
            false;


        buttonText.classList.remove(
            "hidden"
        );


        loadingText.classList.add(
            "hidden"
        );

    }
);


// ============================================================
// FACTORS
// ============================================================

function renderFactors(
    factors
) {

    const container =
        document.getElementById(
            "factorList"
        );


    container.innerHTML = "";


    factors.forEach(
        factor => {

            let percentage =
                Number(
                    factor.value
                );


            percentage =
                Math.max(
                    0,
                    Math.min(
                        100,
                        percentage
                    )
                );


            const item =
                document.createElement(
                    "div"
                );


            item.className =
                "factor";


            item.innerHTML = `

                <div class="factor-top">

                    <strong>
                        ${factor.name}
                    </strong>

                    <span>
                        ${factor.value}
                    </span>

                </div>

                <div class="factor-bar">

                    <div
                        class="factor-fill"
                        style="width:${percentage}%">

                    </div>

                </div>

            `;


            container.appendChild(
                item
            );

        }
    );

}


// ============================================================
// RECOMMENDATIONS
// ============================================================

function renderRecommendations(
    recommendations
) {

    const container =
        document.getElementById(
            "recommendationList"
        );


    container.innerHTML = "";


    recommendations.forEach(
        recommendation => {

            const item =
                document.createElement(
                    "div"
                );


            item.className =
                "recommendation";


            item.textContent =
                "- " +
                recommendation;


            container.appendChild(
                item
            );

        }
    );

}


// ============================================================
// HISTORY
// ============================================================

function savePrediction(
    prediction
) {

    history.unshift(
        prediction
    );


    // Keep last 20

    history =
        history.slice(
            0,
            20
        );


    localStorage.setItem(
        "studentPredictionHistory",
        JSON.stringify(history)
    );

}


function renderHistory() {

    const container =
        document.getElementById(
            "historyTable"
        );


    const count =
        document.getElementById(
            "historyCount"
        );


    const average =
        document.getElementById(
            "historyAverage"
        );


    const highest =
        document.getElementById(
            "historyHighest"
        );


    count.textContent =
        history.length;


    if (
        history.length === 0
    ) {

        average.textContent =
            "0";

        highest.textContent =
            "0";

        container.innerHTML = `

            <div class="empty-history">

                No predictions yet.

                <br><br>

                Go to Prediction and
                generate your first result.

            </div>

        `;

        return;

    }


    const scores =
        history.map(
            item =>
                Number(
                    item.score
                )
        );


    const avg =
        scores.reduce(
            (sum, value) =>
                sum + value,
            0
        ) /
        scores.length;


    average.textContent =
        avg.toFixed(2);


    highest.textContent =
        Math.max(
            ...scores
        ).toFixed(2);


    let html = `

        <table class="history-table">

            <thead>

                <tr>

                    <th>
                        Date
                    </th>

                    <th>
                        Score
                    </th>

                    <th>
                        Performance
                    </th>

                    <th>
                        Hours
                    </th>

                    <th>
                        Attendance
                    </th>

                </tr>

            </thead>

            <tbody>

    `;


    history.forEach(
        item => {

            html += `

                <tr>

                    <td>
                        ${item.date}
                    </td>

                    <td>
                        <strong>
                            ${item.score}
                        </strong>
                    </td>

                    <td>
                        ${item.performance}
                    </td>

                    <td>
                        ${item.inputs.Hours_Studied}
                    </td>

                    <td>
                        ${item.inputs.Attendance}%
                    </td>

                </tr>

            `;

        }
    );


    html += `

            </tbody>

        </table>

    `;


    container.innerHTML =
        html;

}


function clearHistory() {

    if (
        !confirm(
            "Clear all prediction history?"
        )
    ) {

        return;

    }


    history = [];


    localStorage.removeItem(
        "studentPredictionHistory"
    );


    renderHistory();

}


// ============================================================
// CLEAR CURRENT PREDICTION
// ============================================================

function clearPrediction() {

    form.reset();


    resultContent.classList.add(
        "hidden"
    );


    resultEmpty.classList.remove(
        "hidden"
    );


    lastPrediction = null;

}


// ============================================================
// DOWNLOAD REPORT
// ============================================================

function downloadReport() {

    if (!lastPrediction) {

        alert(
            "Generate a prediction first."
        );

        return;

    }


    const report = `

STUDENT PERFORMANCE AI
======================

Student Performance Prediction Report

Date:
${lastPrediction.date}


PREDICTED SCORE
---------------
${lastPrediction.score} / 100


PERFORMANCE
-----------
${lastPrediction.performance}


KEY FACTORS
-----------

${lastPrediction.factors
    .map(
        factor =>
            `${factor.name}: ${factor.value}`
    )
    .join("\n")}


AI RECOMMENDATIONS
------------------

${lastPrediction.recommendations
    .map(
        recommendation =>
            "- " + recommendation
    )
    .join("\n")}


INPUT DATA
----------

${Object.entries(
    lastPrediction.inputs
)
.map(
    ([key, value]) =>
        `${key}: ${value}`
)
.join("\n")}


======================
Generated by StudentAI
Machine Learning Project

    `.trim();


    const blob =
        new Blob(
            [report],
            {
                type:
                    "text/plain"
            }
        );


    const url =
        URL.createObjectURL(
            blob
        );


    const link =
        document.createElement(
            "a"
        );


    link.href =
        url;


    link.download =
        "Student_Performance_Report.txt";


    link.click();


    URL.revokeObjectURL(
        url
    );

}


// ============================================================
// CHARTS
// ============================================================

let chartsInitialized =
    false;


function initializeCharts() {

    if (
        chartsInitialized
    ) {

        return;

    }


    if (
        typeof Chart ===
        "undefined"
    ) {

        console.warn(
            "Chart.js not loaded."
        );

        return;

    }


    chartsInitialized =
        true;


    // ----------------------------------------------
    // SCORE DISTRIBUTION
    // ----------------------------------------------

    const scoreCanvas =
        document.getElementById(
            "scoreChart"
        );


    if (scoreCanvas) {

        new Chart(
            scoreCanvas,
            {

                type: "bar",

                data: {

                    labels: [
                        "<60",
                        "60-69",
                        "70-79",
                        "80-89",
                        "90+"
                    ],

                    datasets: [

                        {

                            label:
                                "Students",

                            data: [

                                analyticsData.score_distribution?.below_60 || 0,

                                analyticsData.score_distribution?.["60_69"] || 0,

                                analyticsData.score_distribution?.["70_79"] || 0,

                                analyticsData.score_distribution?.["80_89"] || 0,

                                analyticsData.score_distribution?.["90_plus"] || 0

                            ]

                        }

                    ]

                },

                options: {

                    responsive: true,

                    maintainAspectRatio:
                        false,

                    plugins: {

                        legend: {

                            display: false

                        }

                    }

                }

            }
        );

    }


    // ----------------------------------------------
    // ATTENDANCE
    // ----------------------------------------------

    const attendanceCanvas =
        document.getElementById(
            "attendanceChart"
        );


    if (attendanceCanvas) {

        new Chart(
            attendanceCanvas,
            {

                type: "scatter",

                data: {

                    datasets: [

                        {

                            label:
                                "Students",

                            data:

                                (analyticsData.attendance_scores || [])

                                .map(
                                    point => ({
                                        x: point[0],
                                        y: point[1]
                                    })
                                )

                        }

                    ]

                },

                options: {

                    responsive: true,

                    maintainAspectRatio:
                        false,

                    scales: {

                        x: {

                            title: {

                                display: true,

                                text:
                                    "Attendance"

                            }

                        },

                        y: {

                            title: {

                                display: true,

                                text:
                                    "Exam Score"

                            }

                        }

                    }

                }

            }
        );

    }


    // ----------------------------------------------
    // STUDY HOURS
    // ----------------------------------------------

    const studyCanvas =
        document.getElementById(
            "studyChart"
        );


    if (studyCanvas) {

        new Chart(
            studyCanvas,
            {

                type: "scatter",

                data: {

                    datasets: [

                        {

                            label:
                                "Students",

                            data:

                                (analyticsData.study_scores || [])

                                .map(
                                    point => ({
                                        x: point[0],
                                        y: point[1]
                                    })
                                )

                        }

                    ]

                },

                options: {

                    responsive: true,

                    maintainAspectRatio:
                        false,

                    scales: {

                        x: {

                            title: {

                                display: true,

                                text:
                                    "Hours Studied"

                            }

                        },

                        y: {

                            title: {

                                display: true,

                                text:
                                    "Exam Score"

                            }

                        }

                    }

                }

            }
        );

    }

}


// ============================================================
// INITIALIZE
// ============================================================

renderHistory();
