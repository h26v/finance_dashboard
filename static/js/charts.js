document.addEventListener('DOMContentLoaded', function () {
    // Helper function to format Vietnamese currency
    function formatVND(value) {
        return new Intl.NumberFormat('vi-VN').format(value) + ' ₫';
    }
    
    // Variable to store the chart instance
    let incomeVsExpensesChart = null;
    
    // Function to create/update income vs expenses chart
    function createIncomeVsExpensesChart(data) {
        const ctxLine = document.getElementById('incomeVsExpensesChart');
        if (!ctxLine) {
            console.warn('Chart element #incomeVsExpensesChart not found');
            return;
        }
        
        // Destroy existing chart if it exists
        if (incomeVsExpensesChart) {
            incomeVsExpensesChart.destroy();
        }
        
        if (!data || !data.labels || data.labels.length === 0) {
            console.log('Income vs Expenses chart: No data available');
            return;
        }
        
        incomeVsExpensesChart = new Chart(ctxLine, {
            type: 'line',
            data: {
                labels: data.labels || [],
                datasets: [{
                    label: 'Thu nhập',
                    data: data.income || [],
                    borderColor: 'rgb(29, 201, 98)',
                    backgroundColor: 'rgba(29, 201, 98, 0.1)',
                    tension: 0.4,
                    fill: true
                }, {
                    label: 'Chi tiêu',
                    data: data.expenses || [],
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
                        labels: {
                            color: '#9eb7a8',
                            font: {
                                size: 12
                            }
                        }
                    },
                    tooltip: {
                        mode: 'index',
                        intersect: false,
                        backgroundColor: 'rgba(28, 38, 32, 0.95)',
                        titleColor: '#fff',
                        bodyColor: '#9eb7a8',
                        borderColor: '#29382f',
                        borderWidth: 1,
                        callbacks: {
                            label: function(context) {
                                return context.dataset.label + ': ' + formatVND(context.parsed.y);
                            }
                        }
                    }
                },
                scales: {
                    x: {
                        grid: {
                            color: '#29382f'
                        },
                        ticks: {
                            color: '#9eb7a8'
                        }
                    },
                    y: {
                        beginAtZero: true,
                        grid: {
                            color: '#29382f'
                        },
                        ticks: {
                            color: '#9eb7a8',
                            callback: function(value) {
                                return new Intl.NumberFormat('vi-VN').format(value);
                            }
                        }
                    }
                }
            }
        });
    }
    
    // Biểu đồ Line: Income vs Expenses - Initial load
    const ctxLine = document.getElementById('incomeVsExpensesChart');
    if (ctxLine && typeof incomeVsExpensesData !== 'undefined' && incomeVsExpensesData && incomeVsExpensesData.labels && incomeVsExpensesData.labels.length > 0) {
        createIncomeVsExpensesChart(incomeVsExpensesData);
    } else {
        if (!ctxLine) {
            console.warn('Chart element #incomeVsExpensesChart not found');
        } else if (typeof incomeVsExpensesData === 'undefined') {
            console.warn('incomeVsExpensesData is not defined');
        } else if (!incomeVsExpensesData.labels || incomeVsExpensesData.labels.length === 0) {
            console.log('Income vs Expenses chart: No data available');
        }
    }
    
    // Period filter handler
    const periodFilter = document.getElementById('chartPeriodFilter');
    if (periodFilter) {
        periodFilter.addEventListener('change', function() {
            const period = this.value;
            
            // Show loading state
            const chartContainer = document.getElementById('incomeVsExpensesChart');
            if (chartContainer) {
                chartContainer.style.opacity = '0.5';
            }
            
            // Fetch new data
            fetch('/api/chart-data?period=' + period)
                .then(response => response.json())
                .then(data => {
                    createIncomeVsExpensesChart(data);
                    if (chartContainer) {
                        chartContainer.style.opacity = '1';
                    }
                })
                .catch(error => {
                    console.error('Error loading chart data:', error);
                    if (chartContainer) {
                        chartContainer.style.opacity = '1';
                    }
                });
        });
    }

    // Biểu đồ Donut: Expense Categories
    const ctxDonut = document.getElementById('expenseCategoriesChart');
    if (ctxDonut && typeof expenseCategoriesData !== 'undefined' && expenseCategoriesData && expenseCategoriesData.labels && expenseCategoriesData.labels.length > 0) {
        // Generate colors dynamically for any number of categories
        const colors = [
            '#1dc962', '#FD7E14', '#FFC107', '#DC3545', '#0D6EFD', '#6F42C1',
            '#20C997', '#E83E8C', '#6C757D', '#17A2B8', '#28A745', '#FF6384'
        ];
        
        const dynamicColors = expenseCategoriesData.labels.map((_, index) => 
            colors[index % colors.length]
        );
        
        new Chart(ctxDonut, {
            type: 'doughnut',
            data: {
                labels: expenseCategoriesData.labels || [],
                datasets: [{
                    label: 'Chi tiêu',
                    data: expenseCategoriesData.data || [],
                    backgroundColor: dynamicColors,
                    hoverOffset: 4,
                    borderWidth: 2,
                    borderColor: '#1c2620'
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        position: 'bottom',
                        labels: {
                            color: '#9eb7a8',
                            font: {
                                size: 11
                            },
                            padding: 10
                        }
                    },
                    tooltip: {
                        backgroundColor: 'rgba(28, 38, 32, 0.95)',
                        titleColor: '#fff',
                        bodyColor: '#9eb7a8',
                        borderColor: '#29382f',
                        borderWidth: 1,
                        callbacks: {
                            label: function(context) {
                                const total = context.dataset.data.reduce((a, b) => a + b, 0);
                                const percentage = ((context.parsed / total) * 100).toFixed(1);
                                return context.label + ': ' + formatVND(context.parsed) + ' (' + percentage + '%)';
                            }
                        }
                    }
                }
            }
        });
    } else {
        if (!ctxDonut) {
            console.warn('Chart element #expenseCategoriesChart not found');
        } else if (typeof expenseCategoriesData === 'undefined') {
            console.warn('expenseCategoriesData is not defined');
        } else if (!expenseCategoriesData.labels || expenseCategoriesData.labels.length === 0) {
            console.log('Expense Categories chart: No data available');
        }
    }
});
