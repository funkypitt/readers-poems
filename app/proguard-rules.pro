# Keep enums and Android entry points intact under R8
-keepclassmembers enum com.freedomfighter.readerspoems.** {
    public static **[] values();
    public static ** valueOf(java.lang.String);
}
-keep class com.freedomfighter.readerspoems.PoemProvider { *; }
-keep class com.freedomfighter.readerspoems.DayTickReceiver { *; }
-keep class com.freedomfighter.readerspoems.widget.PoemWidgetProvider { *; }
