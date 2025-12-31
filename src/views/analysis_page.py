"""
健康分析页面
"""


from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (
    QComboBox,
    QFrame,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from ..models.daily_record import DailyRecord

# 尝试导入matplotlib
try:
    import matplotlib

    matplotlib.use("Qt5Agg")
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
    from matplotlib.figure import Figure

    plt.rcParams["font.sans-serif"] = ["SimHei", "Microsoft YaHei", "Arial Unicode MS"]
    plt.rcParams["axes.unicode_minus"] = False
    HAS_MATPLOTLIB = True
except ImportError:
    HAS_MATPLOTLIB = False


class AnalysisPage(QWidget):
    """健康分析页面"""

    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        self._init_ui()

    def _init_ui(self):
        """初始化界面"""
        layout = QVBoxLayout(self)
        layout.setSpacing(15)

        # 提示信息
        self.tip_label = QLabel()
        self.tip_label.setStyleSheet("color: #666; font-size: 14px; padding: 10px;")
        layout.addWidget(self.tip_label)

        # 工具栏
        toolbar = QFrame()
        toolbar.setStyleSheet(
            "background-color: white; border-radius: 8px; padding: 10px;"
        )
        toolbar_layout = QHBoxLayout(toolbar)

        toolbar_layout.addWidget(QLabel("分析周期:"))

        self.period_combo = QComboBox()
        self.period_combo.addItems(["近7天", "近30天", "近90天"])
        self.period_combo.setCurrentIndex(1)
        self.period_combo.currentIndexChanged.connect(self.refresh)
        toolbar_layout.addWidget(self.period_combo)

        refresh_btn = QPushButton("刷新")
        refresh_btn.clicked.connect(self.refresh)
        toolbar_layout.addWidget(refresh_btn)

        toolbar_layout.addStretch()

        layout.addWidget(toolbar)

        # 滚动区域
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet(
            "QScrollArea { border: none; background-color: transparent; }"
        )

        scroll_content = QWidget()
        self.content_layout = QVBoxLayout(scroll_content)
        self.content_layout.setSpacing(20)

        scroll.setWidget(scroll_content)
        layout.addWidget(scroll)

        self.refresh()

    def _get_period_days(self) -> int:
        """获取分析周期天数"""
        index = self.period_combo.currentIndex()
        return [7, 30, 90][index]

    def refresh(self):
        """刷新数据"""
        # 清除旧内容
        while self.content_layout.count():
            item = self.content_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        pet = self.main_window.current_pet

        if not pet:
            self.tip_label.setText('请先在顶部选择一个宠物，或前往"宠物管理"添加宠物')
            return

        self.tip_label.setText(f"当前宠物: {pet.name}")

        # 获取分析数据
        days = self._get_period_days()
        analysis = DailyRecord.get_health_analysis(pet.id, days)

        if not analysis["has_data"]:
            no_data = QLabel(
                '暂无足够的日常记录数据进行分析\n请先在"日常记录"中添加记录'
            )
            no_data.setStyleSheet("color: #999; padding: 50px; font-size: 16px;")
            no_data.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.content_layout.addWidget(no_data)
            return

        # 统计卡片
        stats_layout = QGridLayout()
        stats_layout.setSpacing(15)

        stats_layout.addWidget(
            self._create_stat_card(
                "记录天数", f"{analysis['total_records']} 天", "#4CAF50", f"近{days}天"
            ),
            0,
            0,
        )

        if analysis["current_weight"]:
            weight_desc = ""
            if analysis["weight_trend"] is not None:
                if analysis["weight_trend"] > 0:
                    weight_desc = f"增加 {analysis['weight_trend']:.2f}kg"
                elif analysis["weight_trend"] < 0:
                    weight_desc = f"减少 {abs(analysis['weight_trend']):.2f}kg"
                else:
                    weight_desc = "体重稳定"
            stats_layout.addWidget(
                self._create_stat_card(
                    "当前体重",
                    f"{analysis['current_weight']:.2f} kg",
                    "#2196F3",
                    weight_desc,
                ),
                0,
                1,
            )

        stats_layout.addWidget(
            self._create_stat_card(
                "平均运动",
                f"{analysis['avg_exercise_minutes']:.0f} 分钟/天",
                "#9C27B0",
                "每日平均运动时长",
            ),
            0,
            2,
        )

        abnormal_color = (
            "#f44336" if analysis["abnormal_defecation_count"] > 0 else "#4CAF50"
        )
        stats_layout.addWidget(
            self._create_stat_card(
                "排便异常",
                f"{analysis['abnormal_defecation_count']} 次",
                abnormal_color,
                "记录期间",
            ),
            0,
            3,
        )

        stats_frame = QFrame()
        stats_frame.setLayout(stats_layout)
        self.content_layout.addWidget(stats_frame)

        # 饮食分析
        food_group = QGroupBox("饮食分析")
        food_group.setStyleSheet("""
            QGroupBox {
                background-color: white;
                border-radius: 8px;
                font-weight: bold;
                padding-top: 10px;
            }
        """)
        food_layout = QVBoxLayout(food_group)

        food_info = QLabel(f"""
        平均每日进食量: {analysis["avg_food_grams"]:.0f} 克
        平均每日饮水量: {analysis["avg_water_ml"]:.0f} 毫升
        """)
        food_info.setStyleSheet("padding: 15px; font-size: 14px;")
        food_layout.addWidget(food_info)

        self.content_layout.addWidget(food_group)

        # 心情分布
        if analysis["mood_distribution"]:
            mood_group = QGroupBox("心情分布")
            mood_group.setStyleSheet("""
                QGroupBox {
                    background-color: white;
                    border-radius: 8px;
                    font-weight: bold;
                    padding-top: 10px;
                }
            """)
            mood_layout = QVBoxLayout(mood_group)

            mood_colors = {
                "开心": "#4CAF50",
                "正常": "#2196F3",
                "低落": "#FF9800",
                "焦虑": "#f44336",
                "生病": "#9C27B0",
            }

            for mood, count in sorted(
                analysis["mood_distribution"].items(), key=lambda x: x[1], reverse=True
            ):
                color = mood_colors.get(mood, "#666")
                mood_item = QFrame()
                mood_item.setStyleSheet(f"""
                    QFrame {{
                        background-color: {color}20;
                        border-left: 4px solid {color};
                        border-radius: 4px;
                        padding: 10px;
                        margin: 5px 15px;
                    }}
                """)
                item_layout = QHBoxLayout(mood_item)
                item_layout.addWidget(QLabel(mood))
                item_layout.addStretch()
                item_layout.addWidget(QLabel(f"{count} 天"))
                mood_layout.addWidget(mood_item)

            self.content_layout.addWidget(mood_group)

        # 体重趋势图表
        if HAS_MATPLOTLIB and analysis["weights"] and len(analysis["weights"]) >= 2:
            chart_group = QGroupBox("体重趋势")
            chart_group.setStyleSheet("""
                QGroupBox {
                    background-color: white;
                    border-radius: 8px;
                    font-weight: bold;
                    padding-top: 10px;
                }
            """)
            chart_layout = QVBoxLayout(chart_group)

            # 创建图表
            fig = Figure(figsize=(8, 4), dpi=100)
            canvas = FigureCanvas(fig)
            ax = fig.add_subplot(111)

            dates = analysis["dates"][::-1]  # 反转以按时间顺序
            weights = analysis["weights"][::-1]

            ax.plot(
                range(len(weights)),
                weights,
                "o-",
                color="#2196F3",
                linewidth=2,
                markersize=6,
            )
            ax.fill_between(range(len(weights)), weights, alpha=0.3, color="#2196F3")

            ax.set_xlabel("日期")
            ax.set_ylabel("体重 (kg)")
            ax.set_title("体重变化趋势")
            ax.grid(True, linestyle="--", alpha=0.7)

            # 设置x轴标签
            if len(dates) > 10:
                step = len(dates) // 5
                ax.set_xticks(range(0, len(dates), step))
                ax.set_xticklabels(
                    [str(dates[i])[-5:] for i in range(0, len(dates), step)]
                )
            else:
                ax.set_xticks(range(len(dates)))
                ax.set_xticklabels([str(d)[-5:] for d in dates], rotation=45)

            fig.tight_layout()

            chart_layout.addWidget(canvas)
            self.content_layout.addWidget(chart_group)

        # 健康建议
        suggestions = self._generate_suggestions(analysis)
        if suggestions:
            suggestion_group = QGroupBox("健康建议")
            suggestion_group.setStyleSheet("""
                QGroupBox {
                    background-color: white;
                    border-radius: 8px;
                    font-weight: bold;
                    padding-top: 10px;
                }
            """)
            suggestion_layout = QVBoxLayout(suggestion_group)

            for suggestion in suggestions:
                label = QLabel(f"• {suggestion}")
                label.setStyleSheet("padding: 5px 15px; font-size: 14px;")
                label.setWordWrap(True)
                suggestion_layout.addWidget(label)

            self.content_layout.addWidget(suggestion_group)

        self.content_layout.addStretch()

    def _create_stat_card(
        self, title: str, value: str, color: str, description: str = ""
    ) -> QFrame:
        """创建统计卡片"""
        card = QFrame()
        card.setStyleSheet(f"""
            QFrame {{
                background-color: white;
                border-radius: 8px;
                border-left: 4px solid {color};
                padding: 15px;
            }}
        """)
        card.setMinimumHeight(100)

        layout = QVBoxLayout(card)

        title_label = QLabel(title)
        title_label.setStyleSheet("font-size: 12px; color: #666;")
        layout.addWidget(title_label)

        value_label = QLabel(value)
        value_label.setStyleSheet(
            f"font-size: 24px; font-weight: bold; color: {color};"
        )
        layout.addWidget(value_label)

        if description:
            desc_label = QLabel(description)
            desc_label.setStyleSheet("font-size: 11px; color: #999;")
            layout.addWidget(desc_label)

        return card

    def _generate_suggestions(self, analysis: dict) -> list:
        """生成健康建议"""
        suggestions = []

        # 运动建议
        if analysis["avg_exercise_minutes"] < 15:
            suggestions.append("宠物运动量偏少，建议每天至少保证15-30分钟的运动时间")
        elif analysis["avg_exercise_minutes"] > 120:
            suggestions.append("运动量较大，注意观察宠物是否过度疲劳")

        # 排便建议
        if analysis["abnormal_defecation_count"] > 3:
            suggestions.append("排便异常次数较多，建议检查饮食是否合适，必要时咨询兽医")

        # 体重建议
        if analysis["weight_trend"] is not None:
            if analysis["weight_trend"] > 0.5:
                suggestions.append("体重有所增加，建议适当控制饮食或增加运动量")
            elif analysis["weight_trend"] < -0.5:
                suggestions.append("体重有所下降，请关注宠物食欲和健康状况")

        # 饮食建议
        if analysis["avg_water_ml"] < 50:
            suggestions.append("饮水量较少，请确保宠物有充足的饮用水")

        # 心情建议
        mood_dist = analysis.get("mood_distribution", {})
        negative_moods = (
            mood_dist.get("低落", 0)
            + mood_dist.get("焦虑", 0)
            + mood_dist.get("生病", 0)
        )
        total_moods = sum(mood_dist.values()) if mood_dist else 0

        if total_moods > 0 and negative_moods / total_moods > 0.3:
            suggestions.append(
                "近期消极情绪较多，请多陪伴宠物，必要时咨询兽医检查健康状况"
            )

        if not suggestions:
            suggestions.append("宠物整体健康状况良好，请继续保持！")

        return suggestions
