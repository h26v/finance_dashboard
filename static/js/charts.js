document.addEventListener('DOMContentLoaded', function () {
    // Biểu đồ Line: Income vs Expenses
    const ctxLine = document.getElementById('incomeVsExpensesChart');
    if (ctxLine && incomeVsExpensesData && incomeVsExpensesData.labels) {
        new Chart(ctxLine, {
            type: 'line',
            data: {
                labels: incomeVsExpensesData.labels || [],
                datasets: [{
                    label: 'Income',
                    data: incomeVsExpensesData.income || [],
                    borderColor: 'rgb(0, 168, 139)',
                    backgroundColor: 'rgba(0, 168, 139, 0.1)',
                    tension: 0.4,
                    fill: true
                }, {
                    label: 'Expenses',
                    data: incomeVsExpensesData.expenses || [],
                    borderColor: 'rgb(220, 53, 69)',
                    backgroundColor: 'rgba(220, 53, 69, 0.1)',
                    tension: 0.4,
                    fill: true
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        position: 'top',
                    },
                    tooltip: {
                        mode: 'index',
                        intersect: false,
                        callbacks: {
                            label: function(context) {
                                return context.dataset.label + ': $' + context.parsed.y.toFixed(2);
                            }
                        }
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        ticks: {
                            callback: function(value) {
                                return '$' + value.toFixed(0);
                            }
                        }
                    }
                }
            }
        });
    } else {
        console.error('Income vs Expenses chart data is missing or invalid');
        // Show error message to user
        const errorDiv = document.getElementById('incomeVsExpensesChartError');
        const containerDiv = document.getElementById('incomeVsExpensesChartContainer');
        if (errorDiv && containerDiv) {
            containerDiv.style.display = 'none';
            errorDiv.style.display = 'block';
        }
    }

    // Biểu đồ Donut: Expense Categories
    const ctxDonut = document.getElementById('expenseCategoriesChart');
    if (ctxDonut && expenseCategoriesData && expenseCategoriesData.labels) {
        // Generate colors dynamically for any number of categories
        const colors = [
            '#00A88B', '#FD7E14', '#FFC107', '#DC3545', '#0D6EFD', '#6F42C1',
            '#20C997', '#6F42C1', '#E83E8C', '#6C757D', '#17A2B8', '#28A745'
        ];
        
        const dynamicColors = expenseCategoriesData.labels.map((_, index) => 
            colors[index % colors.length]
        );
        
        new Chart(ctxDonut, {
            type: 'doughnut',
            data: {
                labels: expenseCategoriesData.labels || [],
                datasets: [{
                    label: 'Expenses',
                    data: expenseCategoriesData.data || [],
                    backgroundColor: dynamicColors,
                    hoverOffset: 4
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        position: 'bottom',
                    },
                    tooltip: {
                        callbacks: {
                            label: function(context) {
                                const total = context.dataset.data.reduce((a, b) => a + b, 0);
                                const percentage = ((context.parsed / total) * 100).toFixed(1);
                                return context.label + ': $' + context.parsed.toFixed(2) + ' (' + percentage + '%)';
                            }
                        }
                    }
                }
            }
        });
    } else {
        console.error('Expense Categories chart data is missing or invalid');
        // Show error message to user
        const errorDiv = document.getElementById('expenseCategoriesChartError');
        const containerDiv = document.getElementById('expenseCategoriesChartContainer');
        if (errorDiv && containerDiv) {
            containerDiv.style.display = 'none';
            errorDiv.style.display = 'block';
        }
    }
});