var BLUE_CANVAS_SETUP={connectorUrl:"https://onlinesurvey.cityu.edu.hk/BlueConnectorInstance/",canvasAPI:window.location.origin,domainName:"com.explorance",consumerID:"4ka4tx4nLdejNUrQDGL9zA==",defaultLanguage:"en-us"},BlueCanvasJS=document.createElement("script");BlueCanvasJS.setAttribute("type","text/javascript");BlueCanvasJS.setAttribute("src","https://onlinesurvey.cityu.edu.hk/BlueConnectorInstance//Scripts/Canvas/BlueCanvas.min.js");BlueCanvasJS.async=!0;document.getElementsByTagName("head")[0].appendChild(BlueCanvasJS);







/*
 City University of Hong Kong
 Canvas Override JS
 */

const EXECUTION_MODE_DEVELOPMENT = "development";
const EXECUTION_MODE_PRODUCTION = "production";
var _execution_mode = EXECUTION_MODE_DEVELOPMENT;

// redirect away from ldap login page
if (window.location.href == "https://canvas.cityu.edu.hk/login/ldap")
{
	window.location.replace ("https://canvas.cityu.edu.hk");
}




/*
 Environment for CityUHK objects
 */
Object.assign(ENV,{})







// roles flag
var _is_admin = false;

check_user_roles ();

/*
 Check user roles
 */
function check_user_roles ()
{
	var t_roles_array = ENV ["current_user_roles"];

	if (t_roles_array != null)
	{
		if (t_roles_array.indexOf ("admin") != -1)
		{
			_is_admin = true;
		}
	}
}

/*
 Console log
 */
function console_log (p_message)
{
	if (_execution_mode == EXECUTION_MODE_DEVELOPMENT)
	{
		console.log (p_message);
	}
}

/*
 On a particular page handler
 */
function h_page (p_regex, p_function)
{
	var t_pathname = location.pathname;

	console_log ("h_page " + t_pathname);

	if (t_pathname.match (p_regex))
	{
		p_function ();
	}
}

/*
 Element rendered handler
 */
function h_element_rendered (p_selector, p_function, p_attempt_number)
{
	console_log ("h_element_rendered " + p_selector + " " + p_attempt_number);

	var t_element = $ (p_selector);

	p_attempt_number = ++p_attempt_number || 1;

	// if element found, call function on element
	if (t_element.length)
	{
		return p_function (t_element);
	}

	// stop when reaching 0
	if (p_attempt_number <= 0)
	{
		return;
	}

	p_attempt_number = p_attempt_number - 1;

	setTimeout (h_element_rendered, 250, p_selector, p_function, p_attempt_number);
}

/*
 Element rendered handler (no console log)
 */
function h_element_rendered_nolog (p_selector, p_function, p_attempt_number)
{
	var t_element = $ (p_selector);

	p_attempt_number = ++p_attempt_number || 1;

	// if element found, call function on element
	if (t_element.length)
	{
		return p_function (t_element);
	}

	// stop when reaching 0
	if (p_attempt_number <= 0)
	{
		return;
	}

	p_attempt_number = p_attempt_number - 1;

	setTimeout (arguments.callee.name, 250, p_selector, p_function, p_attempt_number);
}








/* ======================================================================= */
/* =========================== "Help" menu =============================== */
/* ======================================================================= */

help_menu_tray ();

function help_menu_tray ()
{
	console_log ("help_menu_tray");
	h_element_rendered('#global_nav_help_link', h_help_link_rendered, 60);
}

function h_help_link_rendered ()
{
	console_log("h_help_link_rendered");
	var t_help_link = document.getElementById("global_nav_help_link");
	t_help_link.onclick = h_help_link_click;
}

function h_help_link_click ()
{
	console_log ("h_help_link_click");
	h_element_rendered('#help_tray', hide_help_panda, 60);
}

function hide_help_panda()
{
	const HELP_TRAY = "#help_tray";
	const HELP_PANDA_ELEMENT = "img[data-testid='cheerful-panda-svg']";

	h_element_rendered (HELP_TRAY,
		function (el)
		{
			$ (HELP_PANDA_ELEMENT).hide ();
		}
	);

}








/* ======================================================================= */
/* =========================== All courses =============================== */
/* ======================================================================= */

/*
 Courses page mods
 */
h_page (/\/courses$/, courses_rename_browse_courses);

/* Rename "Browse more courses" in courses page */
function courses_rename_browse_courses ()
{
	console_log ("courses_rename_browse_courses");

	const COURSES_BROWSE_MORE_ELEMENT = "#content a[href='/search/all_courses/']";
	const COURSES_BROWSE_MORE_TEXT_MOD = "Self-Access Course List";

	$ (COURSES_BROWSE_MORE_ELEMENT).text (COURSES_BROWSE_MORE_TEXT_MOD);
}








/* ======================================================================= */
/* ========================== User "Settings" ============================ */
/* ======================================================================= */

/*
 User Settings page mods
 */
h_page (/\/profile\/settings$/, user_settings_mod);

function user_settings_mod ()
{
	default_email_warning ();
}

function default_email_warning ()
{
	console_log ("default_email_warning");

	const DEFAULT_EMAIL_SELECT = "#default_email_id";

	h_element_rendered (DEFAULT_EMAIL_SELECT,
						function (el)
						{
							$ (DEFAULT_EMAIL_SELECT).after ("<br><span style='color:#99124B; font-size: 80%; font-style: italic; line-height: 0.8 !important;'>Please make sure <strong>Default Email</strong> is YourEID@cityu.edu.hk or YourEID-c@my.cityu.edu.hk. Otherwise, you will encounter access issues with third-party tools such as Zoom.</span>");
						}
	);
}








/* ======================================================================= */
/* ========================= Course "Settings" =========================== */
/* ======================================================================= */

/*
 Courses settings mods
 */
h_page (/\/courses\/\d+\/settings$/, courses_settings_mod);

function courses_settings_mod ()
{
	console_log ("courses_settings_mod");

	if (_is_admin == false)
	{
		courses_settings_remove_delete_conclude ();
		courses_settings_remove_public_visibility ();
		courses_settings_remove_more_options ();
	}

	course_settings_move_commons_to_end ();
}

/* Remove "Permanently Delete" and "Conclude" course */
function courses_settings_remove_delete_conclude ()
{
	console_log ("courses_settings_remove_delete_conclude");

	const COURSES_SETTINGS_CONCLUDE_COURSE_ELEMENT = "#right-side a[href$='event=conclude']";
	const COURSES_SETTINGS_DELETE_COURSE_ELEMENT = "#right-side a[href$='event=delete']";

	$ (COURSES_SETTINGS_CONCLUDE_COURSE_ELEMENT).hide ();
	$ (COURSES_SETTINGS_DELETE_COURSE_ELEMENT).hide ();
}

/* Remove public visibility options */
function courses_settings_remove_public_visibility ()
{
	console_log ("courses_settings_remove_public_visibility");

	const COURSES_SETTINGS_VISIBILITY_SELECT = "#course_visibility #course_course_visibility";
	const COURSES_SETTINGS_VISIBILITY_CUSTOM_INPUT = "#course_visibility #course_custom_course_visibility";
	const COURSES_SETTINGS_VISIBILITY_INDEXED_INPUT = "#course_visibility #course_indexed";
	const COURSES_SETTINGS_VISIBILITY_BR = "#course_visibility br";

	$ (COURSES_SETTINGS_VISIBILITY_SELECT).parent ().hide ();
	$ (COURSES_SETTINGS_VISIBILITY_CUSTOM_INPUT).parent ().hide ();
	$ (COURSES_SETTINGS_VISIBILITY_INDEXED_INPUT).parent ().hide ();
	$ (COURSES_SETTINGS_VISIBILITY_BR).hide ();
}

/* Remove some items in more options */
function courses_settings_remove_more_options ()
{
	console_log ("courses_settings_remove_more_options");

	const COURSES_SETTINGS_SELF_ENROLLMENT = "#course_self_enrollment";
	const COURSES_SETTINGS_SELF_ENROLLMENT_LABEL = ".course_form_more_options label[for='course_self_enrollment']";

	// don't try to manipulate open_enrollment_holder as that is controlled by the previous checkbox
	// that will override this JS hidden
	const COURSES_SETTINGS_OPEN_ENROLLMENT = "#course_open_enrollment";
	const COURSES_SETTINGS_OPEN_ENROLLMENT_LABEL = ".course_form_more_options label[for='course_open_enrollment']";

	$ (COURSES_SETTINGS_SELF_ENROLLMENT).hide ();
	$ (COURSES_SETTINGS_SELF_ENROLLMENT_LABEL).hide ();
	$ (COURSES_SETTINGS_OPEN_ENROLLMENT).hide ();
	$ (COURSES_SETTINGS_OPEN_ENROLLMENT_LABEL).hide ();
}

/* Move Canvas Commons to the end of the list */
function course_settings_move_commons_to_end ()
{
	console_log ("course_settings_move_commons_to_end");

	const COURSES_SETTINGS_RIGHT_SIDE_SUMMARY_ELEMENT = "#right-side table.summary";
	const COURSES_SETTINGS_RIGHT_SIDE_CANVAS_COMMONS_ELEMENT = "#right-side a:contains('Commons')";

	$ (COURSES_SETTINGS_RIGHT_SIDE_SUMMARY_ELEMENT).before ($ (COURSES_SETTINGS_RIGHT_SIDE_CANVAS_COMMONS_ELEMENT));
}


/*
 Import Content mods
 */

h_page (/\/courses\/\d+\/content_migrations$/, content_migrations_mod);

function content_migrations_mod ()
{
	content_migrations_guide ();
}

/* add Import Content guide */
function content_migrations_guide ()
{
	console_log ("content_migrations_guide");

	const IMPORT_RECOMMENDATION_DIV = "#content";

	h_element_rendered (IMPORT_RECOMMENDATION_DIV,
	                    function (el)
	                    {
		                    $ (IMPORT_RECOMMENDATION_DIV).append (
		                    	'<div style="width: 80%; margin: auto; background-color: #f2ede0; -moz-box-shadow: 6px 6px 0px #e0d8d2; -webkit-box-shadow: 6px 6px 0px #e0d8d2; box-shadow: 6px 6px 0px #e0d8d2; padding: 15px; border: #b5a295 solid 2px; clear:both;"><h3 style="text-align: center; font-style: italic; color: #bf165e;">Notice about content import from previous course</h3><p>Starting Semester A 2021/22, all new Canvas courses have the updated settings (more details: <a href="https://www.cityu.edu.hk/dlsupport/teacher-canvas-newcourse-defaultsettings.html" target="_blank">Default settings of new Canvas courses</a>).</p><p>"Import Course Content" may <span style="color: #bf165e;">overwrite the new settings</span>. After copying content from a previous Canvas course, please check those settings and update according to your preference in the destination Canvas course.</p></div>');
	                    }
	);
}








/* ======================================================================= */
/* ============================= Peoples ================================= */
/* ======================================================================= */

/*
 Peoples page mods
 */
h_page (/\/courses\/\d+\/users$/, course_people_mod);

/* "People" in courses  */
function course_people_mod ()
{
	add_people_popup ();
	people_sisid_option ();
}




/*
 ------ condition (1) - After clicking [+ People] button ------
 */
function add_people_popup ()
{
	console_log ("add_people_popup");

	// check if [+ People] button is rendered
	h_element_rendered ('#addUsers', h_people_add_users_button_rendered, 60);
}

/* [+ People] button rendered handler */
function h_people_add_users_button_rendered ()
{
	console_log ("h_people_add_users_button_rendered");

	// add on click handler to [+ People] button
	var t_add_users_button = document.getElementById ('addUsers');
	t_add_users_button.onclick = h_add_people_button_click;
}

/* [+ People] button click handler  */
function h_add_people_button_click ()
{
	console_log ("h_add_people_button_click");

	// check if "Add People" search area rendered
	h_element_rendered ('.addpeople__peoplesearch', add_people_instruction, 60);
	h_element_rendered ('.addpeople__peoplesearch', change_sisid_input_placeholder, 60);
}

/* Instruction on "Add people" pop-up */
function add_people_instruction ()
{
	console_log("add_people_instruction");

	const ADD_PEOPLE_SEARCH_OPTIONS = ".addpeople__peoplesearch";

	h_element_rendered (ADD_PEOPLE_SEARCH_OPTIONS,
						function (el)
						{
							$ (ADD_PEOPLE_SEARCH_OPTIONS).before ('<div style=\"width: auto; font-size: 14px; clear:both;\">Please choose one of the options and follow <strong><a href="https://www.cityu.edu.hk/dlsupport/teacher-canvas-addmember.html" target="_blank">our guide</a></strong> to add people to your Canvas course.<table style="width: 300px;"><tr><th style="text-align: right;">Login ID:</th><td>Canvas username (CityUHK EID)</td></tr><tr><th style="text-align: right;">SIS ID:</th><td>8-digit Student ID</td></tr></table></div>');
						}
	);
}




/*
 ----------------  (not work, need fix later) ---------------------
 ------ condition (2) - After clicking "SIS ID" option label ------
 */
function people_sisid_option ()
{
	console_log ("people_sisid_option");

	// check if "SIS ID" option label is rendered
	h_element_rendered ('label[for="peoplesearch_radio_sis_user_id"]', h_people_sisid_option_rendered, 60);
}

/* SIS ID option label rendered handler */
function h_people_sisid_option_rendered ()
{
	console_log ("h_people_sisid_option_rendered");

	// add on click handler to add users button
	var t_sisid_label = $('label[for="peoplesearch_radio_sis_user_id"]');
	t_sisid_label.onclick = h_add_people_sisid_option_click;
}

/* SIS ID option label click handler  */
function h_add_people_sisid_option_click ()
{
	console_log ("h_add_people_sisid_option_click");

	// check if SIS ID option label rendered
	h_element_rendered ('label[for="peoplesearch_radio_sis_user_id"]', change_sisid_input_placeholder, 60);
}

/* Change the SIS ID input field placeholder text */
function change_sisid_input_placeholder ()
{
	console_log("change_sisid_input_placeholder");

	const SISID_INPUT_FIELD_ELEMENT = 'textarea[placeholder="student_2708, student_3693"]';

	h_element_rendered (SISID_INPUT_FIELD_ELEMENT,
						function (el)
						{
							$(SISID_INPUT_FIELD_ELEMENT).attr('placeholder', '4012▮▮▮▮, 5098▮▮▮▮');
						}
	);
}






/* ======================================================================= */
/* =========================== Assignments =============================== */
/* ======================================================================= */

/*
 New assignment mods
 */
h_page (/\/courses\/\d+\/assignments\/new$/, assignment_new_mod);
g_link = "../groups";

function assignment_new_mod ()
{
	assignment_new_edit_add_turnitin_guide_link ();
	message_group_member_no_change ();
	//manage_assign_to_instruction ();
	//assignment_new_hide_turnitin_api ();
}

/* add turnitin guide link */
function assignment_new_edit_add_turnitin_guide_link ()
{
	console_log ("assignment_new_add_turnitin_guide_link");

	const ASSIGNMENT_NEW_ONLINE_SUBMISSION_TYPES_DIV = "#assignment_online_submission_types";

	h_element_rendered (ASSIGNMENT_NEW_ONLINE_SUBMISSION_TYPES_DIV,
	                    function (el)
	                    {
		                    $ (ASSIGNMENT_NEW_ONLINE_SUBMISSION_TYPES_DIV).append (
			                    '<div class="subtitle"><i class="icon-info"></i> <a href="https://www.cityu.edu.hk/dlsupport/teacher-canvas-turnitin-create.html" target="_blank" style="font-weight: normal;">How to create Turnitin Assignment?</a> </div>');
	                    }
	);
}

/* add reminder message of confirmed group membership */
function message_group_member_no_change ()
{
	console_log ("message_group_member_no_change");

	const ASSIGNMENT_NEW_GROUP_NO_CHANGE_DIV = "#group_category_options";

	h_element_rendered (ASSIGNMENT_NEW_GROUP_NO_CHANGE_DIV,
		function (el)
		{
			$ (ASSIGNMENT_NEW_GROUP_NO_CHANGE_DIV).append (
				'<div class="subtitle" style="color: #981B49;"><i class="icon-warning"></i> Before the group assignment is published, <ul><li>ALL students must be assigned to <a href="' + g_link + '" target="_blank">Groups</a>.</li><li>Group members should not be changed after submission.</li></ul></div>');
		}
	);
}

/* add "Manage Due Dates and Assign To" instruction */
function manage_assign_to_instruction ()
{
	console_log ("manage_assign_to_instruction");

	const MANAGE_ASSIGN_TO = "#manage-assign-to";
	const FIELDSET_OVERRIDES_WRAPPER = "#overrides-wrapper";

	h_element_rendered (FIELDSET_OVERRIDES_WRAPPER,
						function (el)
						{
							$ (FIELDSET_OVERRIDES_WRAPPER).after ('<div style="max-width: 600px; margin-left: 50px; padding: 24px; color: #2d3b45; background-color: #fdfbf9; border: #e8e4da solid 4px; font-size: 14px;">Please click the <span style="font-size: 125%; font-weight: 600;">Manage Due Dates and Assign To</span> above to set the following fields.<ul><li>Due date (and Time)</li><li>Available from</li><li>Until</li></ul>Remember to click the <strong>Apply</strong> button to update settings.</div><br>');
						}
	);
}

/*
 Edit assignment mods
 */
h_page (/\/courses\/\d+\/assignments\/\d+\/edit$/, assignment_edit_mod);

function assignment_edit_mod ()
{
	assignment_new_edit_add_turnitin_guide_link ();
	//manage_assign_to_instruction ();
	//assignment_edit_hide_turnitin_api ();
}








/* ======================================================================= */
/* ============================= Quizzes ================================= */
/* ======================================================================= */


/*
 Create / Edit quiz mode
 */


h_page (/\/courses\/\d+\/quizzes\/\d+\/edit$/, quiz_edit_mod);

function quiz_edit_mod ()
{
	quiz_lockdown_browser_message ();
	classic_quiz_settings_remove_more_options ();
}


/* Add LockDown Browser message */
function quiz_lockdown_browser_message ()
{
	console_log ("quiz_lockdown_browser_message");

	const QUIZ_SETTINGS_REQUIRE_LOCKDOWN_OPT = ".option-group label[for='quiz_require_lockdown_browser']";

	h_element_rendered (QUIZ_SETTINGS_REQUIRE_LOCKDOWN_OPT,
	                    function (el)
	                    {
		                    $ (QUIZ_SETTINGS_REQUIRE_LOCKDOWN_OPT).after ('<p>If your students must take the quiz using Respondus LockDown Browser, please enable the <strong>Require LockDown Browser for this exam</strong> option on the "LockDown Browser" page by following the <strong><a href="https://www.cityu.edu.hk/dlsupport/teacher-canvas-respondus-lockdown.html" target="_blank">Teacher Guide</a></strong>.</p><p style="margin-bottom: 20px;">Note:  After enabling the LockDown Browser option, <strong>DO NOT omit</strong> the appended string "<u>- Requires Respondus LockDown Browser</u>" on the quiz title.</p>');
	                    }
	);
}

/* Remove more options */
function classic_quiz_settings_remove_more_options ()
{
	console_log ("classic_quiz_settings_remove_more_options");

	const QUIZ_SETTINGS_REQUIRE_LOCKDOWN = ".option-group label[for='quiz_require_lockdown_browser']";
	const QUIZ_SETTINGS_LOCKDOWN_MESSAGE = "#lockdown_browser_suboptions";
	const QUIZ_SETTINGS_LOCKDOWN_RESULTS = "#lockdown_browser_suboptions label[for='quiz_require_lockdown_browser_for_results']";


	$ (QUIZ_SETTINGS_REQUIRE_LOCKDOWN).hide ();
	$ (QUIZ_SETTINGS_LOCKDOWN_MESSAGE).hide ();
	$ (QUIZ_SETTINGS_LOCKDOWN_RESULTS).hide ();
}


/*
 LockDown Browser (launch) mods
 */

h_page (/\/courses\/\d+\/quizzes\/\d+\/lockdown_browser_required$/, lockdown_launch_mod);

function lockdown_launch_mod ()
{
	lockdown_launch_guide_link ();
}

/* add LockDown Browser guide link */
function lockdown_launch_guide_link ()
{
	console_log ("lockdown_launch_guide_link");

	const LOCKDOWN_REQUIRED_DIV = "#content";

	h_element_rendered (LOCKDOWN_REQUIRED_DIV,
	                    function (el)
	                    {
		                    $ (LOCKDOWN_REQUIRED_DIV).append (
		                    	'<br><br><div style="width: 80%; border: 1px #333333 solid; margin: auto; padding: 10px; color: #333333;"><p><b>If you are already running Respondus LockDown Browser and currently seeing this message. <br> Please click on Quizzes from the Course link menu and click on the quiz that <br> you are trying to attempt to continue with the quiz/exam.</b></p><p><br><b>If have not installed Respondus LockDown Browser, you can download it from this link:</b></p><p><a href="https://download.respondus.com/lockdown/download.php?id=997146130">https://download.respondus.com/lockdown/download.php?id=997146130</a></p><p style="color: #d54085;">(LockDown Browser is only available on Windows and Mac OS)</p><br><br><p>After installation,</p><ul><li>Windows:<br>double-click the <strong>LockDown Browser</strong> icon on the desktop, or<br>go to "Start" &gt; locate "All Programs" &gt; click <strong>Respondus</strong> &gt;  click <strong>LockDown Browser</strong><br><br></li><li>Mac OS:<br>open <strong>Applications</strong> folder &gt; click the <strong>LockDown Browser</strong> icon</li></ul></div>');
	                    }
	);
}







/////////////////////////////// Advices for Online Examinations ///////////////////////////////

msg_examination_advice = '<br><br><div class="ic-notification ic-notification--admin-created ic-notification--alert account_notification" style="margin-top: 12px;"><div class="ic-notification__icon" role="presentation"><i class="icon-warning"></i></div><div class="notification_account_content"><div class="ic-notification__content"><div class="ic-notification__message" style="margin-top: -6px; color: #494948; font-size:90%;"><p style="text-align: left !important;">Before conducting in-class assessments using Canvas, whether in Respondus LockDown Browser or conventional web browser, teachers are advised to prepare their <strong style="font-size:110%;"><a href="https://www.cityu.edu.hk/dlsupport/teacher-exam-contingency_canvas-quizzes-assignments.html" target="_blank">contingency plans</a></strong> for potential system failures or technical issues.</p><p>It is also more likely that some students will experience issues when taking Canvas quizzes in Respondus LockDown Browser on their own devices. These issues can arise for several reasons other than a service issue with LockDown Browser, such network settings or anti-virus software that is incompatible with LockDown Browser. When students are required to take Canvas quizzes in Respondus LockDown Browser, it is therefore recommended to use <span style="color:black;">computers in CSC Teaching Studios</span> rather than “Bring Your Own Device” (BYOD), if possible.</p><p>If you cannot reserve the CSC Teaching Studios and the online assessment must be conducted with BYOD, please have <span style="color:black;">all students test Respondus LockDown Browser beforehand with a practice quiz</span>, and prepare enough <span style="color:black;">printed question papers and answer books as a backup</span> in case of technical issues with students\' personal devices.</p></div></div></div>';

/////////////////////////////////////////////////////////////////////////////////////////////


h_page (/\/courses\/\d+\/quizzes$/, quizzes_mod);

function quizzes_mod ()
{
	add_quiz_guides ();
}

function add_quiz_guides ()
{
	const QUIZZES_TOOLBAR_DIV = ".header-bar";
	const ADD_QUIZ_BUTTON = "button[title='Add Quiz']";

	h_element_rendered (ADD_QUIZ_BUTTON,
		function (el)
		{
			$ (QUIZZES_TOOLBAR_DIV).append (msg_examination_advice);
		}
	);
}








/* ======================================================================= */
/* ============================== Files ================================== */
/* ======================================================================= */

/*
 Files page mods
 */
h_page (/\/courses\/\d+\/files$/, course_files_mod);

/* "Files" in courses */
function course_files_mod ()
{
	switch_to_old_msg ();
}

/* Message about the [ Switch to Old Files Page ]  button */
function switch_to_old_msg ()
{
    console_log ("switch_to_old_msg");

    const CONTENT_MAIN_FILES = ".ic-Layout-contentMain";
    const SWITCH_TO_OLD_BUTTON = "button:contains('Switch to Old Files Page')[type='button']";

    h_element_rendered(SWITCH_TO_OLD_BUTTON,
        function (el)
        {
            $ (CONTENT_MAIN_FILES).before ('<div style=\"max-width: 90%; min-width: 240px;  margin: auto; margin-top: 20px; font-size: 16px; clear:both; border: solid 2px #645333; background-color: #FEF7EA; padding: 12px 24px; \">The redesigned "Files" page has been deployed since <a href="https://community.canvaslms.com/t5/Canvas-Releases/Canvas-Release-Notes-2025-07-19/ta-p/647753#toc-hId--1058059628" target="_blank">19 July 2025</a>. If you would like to switch back to the previous interface, please click the <strong style="white-space: nowrap; font-weight: 900 !important;">Switch to Old Files Page</strong> button below.</div>');
        }
    );
}








/* ======================================================================= */
/* =========================== Discussions =============================== */
/* ======================================================================= */

/*
 Discussions page mods
 */
h_page (/\/courses\/\d+\/discussion_topics$/, course_discussions_mod);

/* "Discussions" in courses */
function course_discussions_mod ()
{
	add_warning_personal_info ();
}

/* Message about the personal data warning */
function add_warning_personal_info ()
{
	console_log ("add_warning_personal_info");

	const CONTENT_MAIN_DISCUSSIONS = ".discussions-v2__wrapper";

	h_element_rendered(CONTENT_MAIN_DISCUSSIONS,
		function (el)
		{
			$ (CONTENT_MAIN_DISCUSSIONS).before ('<div class="ic-notification ic-notification--admin-created ic-notification--alert account_notification" style="margin-top: 0; margin-bottom: 32px;"><div class="ic-notification__icon" role="presentation"><i class="icon-warning"></i></div><div class="notification_account_content"><div class="ic-notification__content"><div class="ic-notification__message" style="margin-top: -6px;"><p style="text-align: left !important;">In the "Discussions" and other content areas of Canvas courses, all students and teachers are reminded <span style="color: #981B49;">not to disclose personal contact information (e.g., mobile numbers) or sensitive information (e.g., identity documents)</span>.</p></div></div></div>');
		}
	);
}









/* ======================================================================= */
/* =============================== Zoom ================================== */
/* ======================================================================= */

/*
 Zoom disclaimer starts here
 */


const COOKIE_ZOOM_ACCEPTED = 'is_zoom_accepted';

// zoom a link
const JQ_ZOOM_A_LINK = "a[href*='external_tools']:contains('Zoom')";
var zoom_a_link_href;

// zoom disclaimer div
const DIV_ZOOM_DISCLAIMER = 'zoom_disclaimer';
const JQ_ZOOM_DISCLAIMER = '#' + DIV_ZOOM_DISCLAIMER;
	
// applies to all courses, for production use
h_page (/\/courses\/\d+/, zoom_disclaimer);

// set cookie
function set_cookie (p_name, p_value, p_exp_days)
{
	const ONE_DAY_IN_MS = 86400000;	

	var t_exp_date = new Date ();
	t_exp_date.setTime (t_exp_date.getTime () + (p_exp_days * ONE_DAY_IN_MS));
		
	var t_cookie = p_name + '=' + p_value + '; ';
	var t_expires = 'expires=' + t_exp_date.toUTCString () + '; ';
	var t_cookie_full = t_cookie + t_expires;

	document.cookie = t_cookie_full;
}

// get cookie
function get_cookie (p_name)
{
	var t_cookie_array = document.cookie.split ('; ');
	var t_cookie_array_length = t_cookie_array.length;

	for (var i = 0; i < t_cookie_array_length; i++)
	{
		var t_cookie_pair = t_cookie_array [i].split ('=');
			
		var t_cookie_name = t_cookie_pair [0];
		var t_cookie_value = t_cookie_pair [1];

		if (t_cookie_name === p_name)
		{
			return (t_cookie_value);
		}
	}

	return null;
}

// zoom a link clicked handler
function h_zoom_a_link_clicked (p_event)
{
	console_log (arguments.callee.name);

	p_event.preventDefault ();
	$( JQ_ZOOM_DISCLAIMER ).dialog ( "open" );
}

// zoom a link ready handler
function h_zoom_a_link_ready ()
{
	console_log (arguments.callee.name);

	zoom_a_link_href = $( JQ_ZOOM_A_LINK )[0].href;
	$( JQ_ZOOM_A_LINK ).click (h_zoom_a_link_clicked);
}

// zoom disclaimer ready handler
function h_zoom_disclaimer_ready ()
{
	console_log (arguments.callee.name);

	$( JQ_ZOOM_DISCLAIMER ).dialog
	(
		{
			autoOpen: false,
			resizable: false,
			height: "auto",
			width: 500,
			buttons:
			{
				'Agree and continue': function ()
				{
					// as requested by management, cookie logic is disabled
					// 2021-01-07: cookie logic (1 day) is enabled
					set_cookie (COOKIE_ZOOM_ACCEPTED, 'true', 1);

					window.location.href = zoom_a_link_href;

				},
				Cancel: function ()
				{
					console_log ('cancel');
					$( this ).dialog( 'close' );
				}
			}
		}
	);
}

// zoom disclaimer initialisation function
function zoom_disclaimer ()
{
	console_log (arguments.callee.name);

	// only implement if zoom link presents
	if ($( JQ_ZOOM_A_LINK ).length > 0)
	{
		// only implement if cookie is null
		if (get_cookie (COOKIE_ZOOM_ACCEPTED) == null)
		{
			// continue only if jquery ui dialog presents
			//
			// note: sometimes jquery ui dialog will failed to load
			// for example when user is loading the Announcements page
			// should revisit in the future whether such a checking is still necessary
			//
			if (jQuery.ui.dialog)
			{
				// prepare zoom disclaimer popup
				var t_zoom_div = '<div id="' + DIV_ZOOM_DISCLAIMER + '" title="Notes to users"><p>All university members, physical or online, are requested to:</p><ul><li>be civil and respectful to others;</li><li>engage in rational exchange and be law abiding;</li><li>refrain from making attacks on individuals or groups with unfounded allegations, and</li><li>behave politely with no use of abusive or inflammatory language.</li></ul><p>The intellectual property rights of all the course contents, including the downloadable (or otherwise) materials and video recordings, belong to the staff concerned. Sharing of these materials to others without the explicit and prior permission from the owner is considered illegal and strictly prohibited. To prevent illegal sharing, all video recordings are embedded with hidden watermark.</p><p>Violation of the above, including obstruction or disruption of any academic activities, is considered improper and may be deemed as misconduct as laid down in the <a href="https://www.cityu.edu.hk/studentlife/about_us-sdc.aspx" target="_blank">Code of Student Conduct</a>. Students are also reminded to observe the <a href="https://www.cityu.edu.hk/policies/itpolicy/policies-on-use-of-it-services-and-resources" target="_blank">Policies on the Use of IT Services and Resources</a> and the <a href="https://www.cityu.edu.hk/policies/ippolicy/IPPolicy.pdf" target="_blank">University Policy on Intellectual Property</a>.</p></div>';

				// add page to body
				$( t_zoom_div ).appendTo (document.body);

				// zoom a link rendered
				$( JQ_ZOOM_A_LINK ).ready (h_zoom_a_link_ready);
		
				// zoom disclaimer rendered
				$( JQ_ZOOM_DISCLAIMER ).ready (h_zoom_disclaimer_ready);
			}
			else
			{
				// try again later
				console_log ('jquery ui dialog not available');
				setTimeout(() => { zoom_disclaimer (); }, 100);
			}
		}
	}
}

/*
 Zoom disclaimer ends
 */




/*
 Gradebook important note
 */

h_page (/\/courses\/\d+\/gradebook$/, gradebook_toolbar_mod);

function gradebook_toolbar_mod ()
{
	gradebook_toolbar_message ();
}

 /* add message */
function gradebook_toolbar_message ()
{
	const GRADE_TOOLBAR_DIV = ".assignment-gradebook-container .accessibility_warning";

	h_element_rendered (GRADE_TOOLBAR_DIV,
						function (el)
						{
							$ (GRADE_TOOLBAR_DIV).append (
								'<br><div class="ic-notification ic-notification--admin-created ic-notification--alert account_notification"><div class="ic-notification__icon" role="presentation"><i class="icon-warning"></i></div><div class="notification_account_content"><div class="ic-notification__content"><div class="ic-notification__message" style="margin-top: -6px; color: #494948;"><p>Before updating a batch of grades with "<span style="color:black;">Import Grades</span>" or "<span style="color:black;">Curve Grades</span>", please <strong><a href="https://community.instructure.com/en/kb/articles/660866-how-do-i-export-grades-in-the-gradebook" target="_blank">export and save a copy of the gradebook as a backup</a></strong>. This allows you to restore the previous version if any mistakes occur.</p><p>The gradebook data should be used only for teaching related purposes and should not be kept longer than is necessary. Reasonable precautions should also be taken to protect the information against unauthorized access, disclosure, or misuse. <strong style="color:#CC103C;">Do not publish or announce any grade data elsewhere within Canvas courses.</strong></p></div></div></div>');
						}
	);
}




/* (HTML code)

<br><div id="canvas-grades-univdata-note" class="msg-grades-note msg-grades-note--admin-created msg-grades-note--alert"><div class="msg-grades-note__icon" role="presentation"><i class="icon-warning"></i><span class="screenreader-only">important note</span></div><div><div class="msg-grades-note__content"><div class="msg-grades-note__message"><span class="notification_message"><p>Please be reminded about the importance of maintaining the confidentiality of University data (in paper or electronic form). The gradebook data should be used only for teaching related purposes and should not be kept longer than is necessary. Reasonable precautions should also be taken to protect the information against unauthorized access, disclosure or transmission, or misuse.</p></span></div><div class="msg-grades-note__actions"><a href="#" class="Button Button--icon-action" onclick="closePolicyMsg()"  title="close" role="button"><i class="icon-x"></i><span class="screenreader-only">close</span></a></div><script>function closePolicyMsg() { $("#canvas-grades-univdata-note").hide(); }</script></div></div></div>

<br>
<div id="canvas-grades-univdata-note" class="msg-grades-note msg-grades-note--admin-created msg-grades-note--alert">
	<div class="msg-grades-note__icon" role="presentation">
		<i class="icon-warning"></i><span class="screenreader-only">important note</span>
	</div>
	<div>
		<div class="msg-grades-note__content">
			<div class="msg-grades-note__message">
				<span class="notification_message"><p>Please be reminded about the importance of maintaining the confidentiality of University data (in paper or electronic form). The gradebook data should be used only for teaching related purposes and should not be kept longer than is necessary. Reasonable precautions should also be taken to protect the information against unauthorized access, disclosure or transmission, or misuse.</p></span>
			</div>
			<div class="msg-grades-note__actions">
				<a href="#" class="Button Button--icon-action" onclick="closePolicyMsg()" title="close" role="button"><i class="icon-x"></i><span class="screenreader-only">close</span></a>
			</div>
			<script>function closePolicyMsg() {
				$("#canvas-grades-univdata-note").hide();
			}
			</script>
		</div>
	</div>
</div>
*/


/*
 (end) Gradebook important note
 */








/* ======================================================================= */
/* ====================== links of CityU policies ======================== */
/* ======================================================================= */

 /*
 links of CityU policies shown on dashboard
 */


// message between global announcements and "Dashboard"
//

dashboard_message_policy_cityu ();
function dashboard_message_policy_cityu ()
{
	console_log("dashboard_message_policy_cityu");
	const DASHBOARD = "#dashboard";
	const IMPORT_ANNOUNCEMENT_WRAPPER = "#announcementWrapper";
	const DASHBOARD_HEADER = "#dashboard_header_container";
	h_element_rendered (DASHBOARD,
						function (el)
						{
							$ (DASHBOARD).before (
		                    	'<div id="links-policy-cityu" style="width: 100%; margin: auto; margin-top: -16px; margin-bottom: 32px; padding: 0 0 8px 0; border-bottom: #c7cdd1 solid 1px; color: #677179; text-align: center; clear:both;"><a href="https://www.cityu.edu.hk/dlsupport/tools-personal-data-collection.html" target="_blank" style="padding: 0 4px 0 0;">Personal Data Collection</a> &bull; <a href="https://www.cityu.edu.hk/its/policies-guidelines" target="_blank" style="padding: 0 4px;">IT Policies & Guidelines</a> &bull; <a href="https://www.cityu.edu.hk/ah/" target="_blank" style="padding: 0 4px;">Academic Honesty</a> &bull; <a href="https://www.cityu.edu.hk/studentlife/studentlan/cscdp/cscdp.pdf" target="_blank" style="padding: 0 4px;">Code of Student Conduct & Disciplinary Procedure</a> &bull; <a href="https://www.cityu.edu.hk/GenAI/guidelines.htm" target="_blank" style="padding: 0 0 0 4px;">Generative AI</a></div><div style="clear:both; height: 32px;"></div>');
						}
	);
}
































/* ======================================================================= */
/* ======================================================================= */
/* ========================= archived codes ============================== */
/* ======================================================================= */
/* ======================================================================= */








/* ======================================================================= */
/* ========================= Library Resources =========================== */
/* ======================================================================= */








// function for omitting any section code from the course code
/*
function coursecode_clear(course_code_var) {
	crs = course_code_var;
	check_lastThird = crs.charAt(crs.length-3);
	if (check_lastThird.match(/[a-zA-Z]/)) {
		let code_lastThird = crs.charAt(crs.length-3);
		do {
			crs = crs.substring(0, crs.length-3);
			code_lastThird = crs.charAt(crs.length-3);
		} while (code_lastThird.match(/[a-zA-Z]/));
	}
	return crs;
}
*/






/*
LTI Redirect Tool - Library Resources
*/
/*
h_page (/\/courses\/\d+\/external_tools/, nav_libraryres_link_mod);

function nav_libraryres_link_mod ()
{
	// default link
	libres_link_default = "https://lbapp01.lib.cityu.edu.hk/web_page/ref/libres_course.php";
	// prepare the link for course
	libres_link_base = "https://lbapp01.lib.cityu.edu.hk/web_page/ref/libres_course.php?course=";

	course_code_var = $("#breadcrumbs li:nth-child(2)").text(); // retrieve the displayed course code (2nd child li) next to the hamburger icon at the top
	libres_link_href = libres_link_default; // set the "Library Resources" link as the default link

	// term course code must have at least 10 characters
	if (course_code_var.length > 10) {

		// check if the first 6 characters of the displayed course code are numbers (term code)
		if (course_code_var.substring(0,6).match(/^[0-9]+$/) != null) {

			course_code = course_code_var.substring(6); // omit the first 6 digit characters
			libres_link_href = libres_link_base;

			// check if the course is "BB-X" / "BB-C4" / "BB-D4"
			if (course_code.includes("_")) {
				const arrayCourse = course_code.split("_");
				for (i=0; i<arrayCourse.length; i++) {
					if (arrayCourse[i].length >= 6) {
						if (i>0) {
							libres_link_href = libres_link_href + "%20OR%20";
						}
						course_item = coursecode_clear(arrayCourse[i]);
						libres_link_href = libres_link_href + course_item;
					}
				}
			} else {
				course_code = coursecode_clear(course_code);
				libres_link_href = libres_link_href + course_code; // include the course code in the link
			}
		}
	}
	//
	const LIBRARY_IFRAME = "iframe[title='Library Resources']";
	h_element_rendered_nolog (LIBRARY_IFRAME,
		function (el)
		{
			$("#custom_url").val(libres_link_href);
			$(LIBRARY_IFRAME).attr("src", libres_link_href);
		}
	)
}
*/
/*
(end) LTI Redirect Tool - Library Resources
*/








/* ======================================================================= */
/* ============================= Peoples ================================= */
/* ======================================================================= */

/*
 Peoples page mods
 */
//h_page (/\/courses\/\d+\/users/, users_hide_add_options);

/* Hiding add people options in peoples page
function users_hide_add_options ()
{
	console_log ("users_hide_add_options");

	// check if add people button is rendered
	h_element_rendered ('#addUsers', h_users_add_users_button_rendered, 60);
}

var _is_users_login_id_radio_rendered;
 */
/* Add users button rendered handler
function h_users_add_users_button_rendered ()
{
	console_log ("h_users_add_users_button_rendered");

	// add on click handler to add users button
	var t_add_users_button = document.getElementById ('addUsers');
	t_add_users_button.onclick = h_add_users_button_click;
}
 */
/* Add users button click handler
function h_add_users_button_click ()
{
	console_log ("h_add_users_button_click");

	// check if user login id radio rendered
	h_element_rendered ('#peoplesearch_radio_unique_id', h_users_login_id_radio_rendered, 60);
}
 */
/* User login id radio rendered handler
function h_users_login_id_radio_rendered ()
{
	console_log ("h_users_login_id_radio_rendered");

	const USERS_LOGIN_ID_RADIO = "#peoplesearch_radio_unique_id";

	$ (USERS_LOGIN_ID_RADIO).click ();
}
 */







/* ======================================================================= */
/* ========================== Announcements ============================== */
/* ======================================================================= */

/*
 (not used) Create announcement mods

h_page (/\/courses\/\d+\/discussion_topics\/new$/, pre_announcement_create_rename_button);


 (not used) Rename create announcement button label

function pre_announcement_create_rename_button ()
{
	if (location.search.search ("is_announcement=true") != -1)
	{
		announcement_create_rename_button ();
	}
}

function announcement_create_rename_button ()
{
	console_log ("announcement_create_rename_button");

	const ANNOUCEMENT_CREATE_SAVE_BUTTON = "button:contains('Save')[type='submit']";

	h_element_rendered (ANNOUCEMENT_CREATE_SAVE_BUTTON,
	                    function (el)
	                    {
		                    $ (ANNOUCEMENT_CREATE_SAVE_BUTTON).attr ("data-text-while-loading",
		                                                             "Publishing...");
		                    $ (ANNOUCEMENT_CREATE_SAVE_BUTTON).html ("Publish");
	                    }
	)
}
*/







/* ============================ Assignments ============================== */

/* (not used) Hide moderated grading for external tool
function assignment_new_hide_external_moderated ()
{
	console_log ("assignment_new_hide_external_moderated");

	const ASSIGNMENT_NEW_SUBMISSION_TYPE_SELECT = "#assignment_submission_type";
	const ASSIGNMENT_NEW_MODERATED_CHECKBOX = "#assignment_moderated_grading";

	h_element_rendered (ASSIGNMENT_NEW_SUBMISSION_TYPE_SELECT,
	                    function (el)
	                    {
		                    $ (ASSIGNMENT_NEW_SUBMISSION_TYPE_SELECT).change (
			                    function ()
			                    {
				                    var t_moderated_fieldset = $ (
					                    ASSIGNMENT_NEW_MODERATED_CHECKBOX).parent ().parent ().parent ();

				                    if (t_moderated_fieldset.is ('fieldset'))
				                    {
					                    if ($ (ASSIGNMENT_NEW_SUBMISSION_TYPE_SELECT).val () ==
					                        'external_tool')
					                    {
						                    $ (ASSIGNMENT_NEW_MODERATED_CHECKBOX).attr (
							                    'checked',
							                    false);
						                    t_moderated_fieldset.hide ();
					                    }
					                    else
					                    {
						                    t_moderated_fieldset.show ();
					                    }
				                    }
			                    }
		                    );

		                    // execute one time to prevent external tool being selected at the first place
		                    $ (ASSIGNMENT_NEW_SUBMISSION_TYPE_SELECT).change ();
	                    }
	);
} */


/* (not used) Hide moderated grading for external tool
function assignment_edit_hide_external_moderated ()
{
	console_log ("assignment_edit_hide_external_moderated");

	const ASSIGNMENT_EDIT_SUBMISSION_TYPE_SELECT = "#assignment_submission_type";
	const ASSIGNMENT_EDIT_MODERATED_CHECKBOX = "#assignment_moderated_grading";

	h_element_rendered (ASSIGNMENT_EDIT_SUBMISSION_TYPE_SELECT,
	                    function (el)
	                    {
		                    $ (ASSIGNMENT_EDIT_SUBMISSION_TYPE_SELECT).change (
			                    function ()
			                    {
				                    // do only if moderated checkbox is not selected
				                    if ($ (ASSIGNMENT_EDIT_MODERATED_CHECKBOX).is (":checked") == false)
				                    {
					                    var t_moderated_fieldset = $ (
						                    ASSIGNMENT_EDIT_MODERATED_CHECKBOX).parent ().parent ().parent ();

					                    if (t_moderated_fieldset.is ('fieldset'))
					                    {
						                    if ($ (ASSIGNMENT_EDIT_SUBMISSION_TYPE_SELECT).val () ==
						                        'external_tool')
						                    {
							                    $ (ASSIGNMENT_EDIT_MODERATED_CHECKBOX).attr (
								                    'checked',
								                    false);
							                    t_moderated_fieldset.hide ();
						                    }
						                    else
						                    {
							                    t_moderated_fieldset.show ();
						                    }
					                    }
				                    }
			                    }
		                    );

		                    // execute one time to prevent external tool being selected at the first place
		                    $ (ASSIGNMENT_EDIT_SUBMISSION_TYPE_SELECT).change ();
	                    }
	);
} */




/* ============================= Quizzes ================================= */

/* (not used) Add LockDown Browser message
function quiz_lockdown_browser_message ()
{
	console_log ("quiz_lockdown_browser_message");

	const LOCKDOWN_BROWSER_MESSAGE_DIV = "#lockdown_browser_suboptions";

	h_element_rendered (LOCKDOWN_BROWSER_MESSAGE_DIV,
	                    function (el)
	                    {
		                    $ (LOCKDOWN_BROWSER_MESSAGE_DIV).append (
		                    	'<span style="color: #bf165e;">Please contact the Digital Learning Support (<a href="mailto:dl.support@cityu.edu.hk?subject=Use of Respondus LockDown Browser">dl.support@cityu.edu.hk</a>) if you have any inquires about the use of Respondus LockDown Browser. <a href="https://www.cityu.edu.hk/dlsupport/teacher-canvas-respondus-lockdown.html" target="_blank">Click Here</a> for our instructor guide.</span><br><br>');
	                    }
	);
}


// Quizzes page


h_page (/\/courses\/\d+\/quizzes$/, quizzes_mod);

function quizzes_mod ()
{
	add_quiz_guides ();
}

function add_quiz_guides ()
{
	const QUIZZES_TOOLBAR_DIV = ".header-bar";
	const ADD_QUIZ_BUTTON = "button[title='Add Quiz']";

	h_element_rendered (ADD_QUIZ_BUTTON,
						function (el)
						{
							$ (QUIZZES_TOOLBAR_DIV).append (
								'<br><br><div class="ic-notification ic-notification--admin-created ic-notification--alert account_notification" style="margin-top: 20px;"><div class="ic-notification__icon" role="presentation"><i class="icon-warning"></i></div><div class="notification_account_content"><div class="ic-notification__content"><div class="ic-notification__message" style="margin-top: -6px;"><p style="text-align: left !important;">If you create a <strong>survey</strong>, please use <strong><a href="https://community.instructure.com/en/kb/articles/661042-how-do-i-create-a-survey-in-my-course" target="_blank">Classic Quizzes</a></strong> as unexpected issues may occur with the "New Quizzes" survey feature (e.g., Individual student responses cannot be loaded in SpeedGrader).</p></div><div class="ic-notification__actions"><a href="#" class="Button Button--icon-action" onclick="showGlobalAlert()" data-remove=".ic-notification" title="close" role="button"><i class="icon-x"></i><span class="screenreader-only">close</span></a></div></div></div>');
						}
	);
}
*/




/* ============================ New Quizzes ============================== */

/* (not used) Rename save New Quizzes label
function new_quizzes_edit_rename_button ()
{
	console_log ("new_quizzes_edit_rename_button");

	const NEWQUIZZES_CREATE_SAVE_BUTTON = "button:contains('Save')[type='submit']";
	const NEWQUIZZES_EXTERNAL_LINK_URL = "#assignment_external_tool_tag_attributes_url"

	h_element_rendered (NEWQUIZZES_CREATE_SAVE_BUTTON,
	                    function (el)
	                    {
		                    if ($(NEWQUIZZES_EXTERNAL_LINK_URL).val().indexOf('quiz-lti-sin') >= 0)
							{
								$ (NEWQUIZZES_CREATE_SAVE_BUTTON).attr ("data-text-while-loading",
		                                                             "Save & Next...");
		                    	$ (NEWQUIZZES_CREATE_SAVE_BUTTON).html ("Save & Next");
							}
	                    }
	)
}
 */








/* ============================= Gradebook =============================== */

/*
 gradebook mods
 */
// this is not used as it is unstable when the student list is very long
// h_page (/\/courses\/\d+\/gradebook$/, gradebook_rename_secondary_id);

/*
 rename secondary id as cityu eid

function gradebook_rename_secondary_id ()
{
	console_log ("gradebook_rename_secondary_id");

	const GRADEBOOK_FILTER_INPUT = "#gradebook-filter-input";
	const GRADEBOOK_GRID_SECONDARY_ID_SPAN = "span:contains('Secondary ID')";

	h_element_rendered (GRADEBOOK_FILTER_INPUT,
	                    function (el)
	                    {
		                    $ (GRADEBOOK_FILTER_INPUT).attr ('placeholder',
		                                                     'Filter by student name or CityU EID');
		                    $ (GRADEBOOK_GRID_SECONDARY_ID_SPAN) [0].textContent = 'CityU EID';
	                    }
	)
}
 */










// self-enroll course for Grammarly
/*
if (window.location.href == "https://canvas.cityu.edu.hk/enroll/PB8MWK?enrolled=1")
{
	window.location.replace ("https://canvas.cityu.edu.hk/courses/23372");
}
if (window.location.href == "https://canvas.cityu.edu.hk/courses/23372")
{
	$("a").remove(".self_unenrollment_link");
}
*/














/*
 (not used) LTI Redirect Tool - Library Resources (demo 2)


h_page (/\/courses\/\d+\/external_tools/, nav_libraryres_demo2_link_mod);

function nav_libraryres_demo2_link_mod ()
{
	// default link
	libres_link_default = "https://lbapp01.lib.cityu.edu.hk/web_page/ref/libres_course.php";
	// prepare the link for course
	libres_link_base = "https://lbapp01.lib.cityu.edu.hk/web_page/ref/libres_course.php?course=";

	course_code_var = $("#breadcrumbs li:nth-child(2)").text(); // retrieve the displayed course code (2nd child li) next to the hamburger icon at the top
	libres_link_href = libres_link_default; // set the "Library Resources" link as the default link

	// term course code must have at least 10 characters
	if (course_code_var.length > 10) {

		// check if the first 6 characters of the displayed course code are numbers (term code)
		if (course_code_var.substring(0,6).match(/^[0-9]+$/) != null) {

			course_code = course_code_var.substring(6); // omit the first 6 digit characters
			libres_link_href = libres_link_base;

			// check if the course is "BB-X" / "BB-C4" / "BB-D4"
			if (course_code.includes("_")) {
				const arrayCourse = course_code.split("_");
				for (i=0; i<arrayCourse.length; i++) {
					if (arrayCourse[i].length >= 6) {
						if (i>0) {
							libres_link_href = libres_link_href + "%20OR%20";
						}
						course_item = coursecode_clear(arrayCourse[i]);
						libres_link_href = libres_link_href + course_item;
					}
				}
			} else {
				course_code = coursecode_clear(course_code);
				libres_link_href = libres_link_href + course_code; // include the course code in the link
			}
		}
	}
	//
	const LIBRARY_IFRAME = "iframe[title='Library Resources (demo 2)']";
	h_element_rendered_nolog (LIBRARY_IFRAME,
		function (el)
		{
			$("#custom_url").val(libres_link_href);
			$(LIBRARY_IFRAME).attr("src", libres_link_href);
		}
	)
}

(end) LTI Redirect Tool - Library Resources (demo 2)
*/




/*
 (not used) LTI Redirect Tool - Library Find (demo 2)


h_page (/\/courses\/\d+\/external_tools/, nav_libraryfind_demo2_link_mod);

function nav_libraryfind_demo2_link_mod ()
{
	// default link
	//libres_link_default = "https://julac-cuh.primo.exlibrisgroup.com/discovery/search?tab=Everything&search_scope=MyInst_and_CI&sortby=date_d&vid=852JULAC_CUH:CUH_T2";
	libres_link_default = "https://lbapp01.lib.cityu.edu.hk/web_page/ref/libres_course.php";
	// prepare the link for course
	libres_link_base = "https://julac-cuh.primo.exlibrisgroup.com/discovery/search?tab=Everything&search_scope=MyInst_and_CI&sortby=date_d&vid=852JULAC_CUH:CUH_T2&query=any,contains,";

	course_code_var = $("#breadcrumbs li:nth-child(2)").text(); // retrieve the displayed course code (2nd child li) next to the hamburger icon at the top
	libres_link_href = libres_link_default; // set the "Library Resources" link as the default link

	// term course code must have at least 10 characters
	if (course_code_var.length > 10) {

		// check if the first 6 characters of the displayed course code are numbers (term code)
		if (course_code_var.substring(0,6).match(/^[0-9]+$/) != null) {

			course_code = course_code_var.substring(6); // omit the first 6 digit characters
			libres_link_href = libres_link_base;

			// check if the course is "BB-X" / "BB-C4" / "BB-D4"
			if (course_code.includes("_")) {
				const arrayCourse = course_code.split("_");
				for (i=0; i<arrayCourse.length; i++) {
					if (arrayCourse[i].length >= 6) {
						if (i>0) {
							libres_link_href = libres_link_href + "%20OR%20";
						}
						course_item = coursecode_clear(arrayCourse[i]);
						libres_link_href = libres_link_href + course_item;
					}
				}
			} else {
				course_code = coursecode_clear(course_code);
				libres_link_href = libres_link_href + course_code; // include the course code in the link
			}
		}
	}
	//
	const LIBRARY_IFRAME = "iframe[title='Library Find (demo 2)']";
	h_element_rendered_nolog (LIBRARY_IFRAME,
		function (el)
		{
			$("#custom_url").val(libres_link_href);
			$(LIBRARY_IFRAME).attr("src", libres_link_href);
		}
	)
}


(end) LTI Redirect Tool - Library Find (demo 2)
*/




















/*
 (not used) Hide Turnitin API



function assignment_new_hide_turnitin_api ()
{
	console_log ("assignment_new_hide_turnitin_api");

	const ASSIGNMENT_NEW_TURNITIN_LABEL = "#assignment_online_submission_types label[for='assignment_turnitin_enabled']";
	const ASSIGNMENT_NEW_TURNITIN_CHECKBOX = "#assignment_turnitin_enabled";
	const ASSIGNMENT_NEW_TURNITIN_ADVANCED_LINK = "#advanced_turnitin_settings_link";

	h_element_rendered (ASSIGNMENT_NEW_TURNITIN_CHECKBOX,
	                    function (el)
	                    {
		                    $ (ASSIGNMENT_NEW_TURNITIN_LABEL).hide ();
		                    $ (ASSIGNMENT_NEW_TURNITIN_CHECKBOX).hide ();
		                    $ (ASSIGNMENT_NEW_TURNITIN_ADVANCED_LINK).hide ();
	                    }
	);
}



function assignment_edit_hide_turnitin_api ()
{
	console_log ("assignment_edit_hide_turnitin_api");

	const ASSIGNMENT_EDIT_TURNITIN_LABEL = "#assignment_online_submission_types label[for='assignment_turnitin_enabled']";
	const ASSIGNMENT_EDIT_TURNITIN_CHECKBOX = "#assignment_turnitin_enabled";

	h_element_rendered (ASSIGNMENT_EDIT_TURNITIN_CHECKBOX,
	                    function (el)
	                    {
		                    // disable changes if using Turnitin API
		                    if ($ (ASSIGNMENT_EDIT_TURNITIN_CHECKBOX).is (":checked") == true)
		                    {
			                    $ (ASSIGNMENT_EDIT_TURNITIN_CHECKBOX).prop ("disabled", true)
		                    }
		                    // hide it if not using
		                    else
		                    {
			                    $ (ASSIGNMENT_EDIT_TURNITIN_LABEL).hide ();
			                    $ (ASSIGNMENT_EDIT_TURNITIN_CHECKBOX).hide ();
		                    }
	                    }
	);
}



(end)) Hide Turnitin API
 */


















/* ============================ (not used) =============================== */
/* ========================== policy messages ============================ */
/* ======================================================================= */

 /*
 policy message on course invitation for Teacher / TA / Grader / Designer roles



// policy message box with the red background color
//
function message_policy (var_role)
{
	if (var_role.length > 0) {
		role_enrollment = ' <strong>' + var_role + '</strong>'
	} else {
		role_enrollment = ''
	}
	return '<div style="background-color: #bf165e; color: #FFFFFF; margin-top: 10px; margin-bottom: 10px; padding: 20px; text-align: justify;">Please note that the provision to and the privilege of your course user role' + role_enrollment + '.  You are responsible for protecting data privacy when using Canvas. Please visit CityU\'s <a href="https://www.cityu.edu.hk/vpad/dataprotection.htm" target="_blank"><span style="color: #FFFFFF; font-weight: bold; text-decoration: underline;">Data Protection</span></a> and <a href="https://www.cityu.edu.hk/policies/itpolicy/policies-on-use-of-it-services-and-resources" target="_blank"><span style="color: #FFFFFF; font-weight: bold; text-decoration: underline;">Policies on Use of IT Services and Resources</span></a> webpages for more information.</div>';
}

// course invitation: append the policy message box for the role variable
//
function course_invitation_add_policy (policy_role)
{
	const INVITATION_ROLE_DIV = ".ic-notification--success:contains('with the following user role: " + policy_role + "')";
	h_element_rendered_nolog(INVITATION_ROLE_DIV,
		function(el)
		{
			$(INVITATION_ROLE_DIV + " .ic-notification__content").append( message_policy(policy_role) );
		}
	);
}


// course invitation for Teacher
//
function course_invitation_add_policy_teacher ()
{
	courserole = 'Teacher';
	course_invitation_add_policy(courserole);
}


// course invitation for TA
//
function course_invitation_add_policy_ta ()
{
	courserole = 'TA';
	course_invitation_add_policy(courserole);
}


// course invitation for Grader
//
function course_invitation_add_policy_grader ()
{
	courserole = 'Grader';
	course_invitation_add_policy(courserole);
}


// course invitation for Designer
//
function course_invitation_add_policy_designer ()
{
	courserole = 'Designer';
	course_invitation_add_policy(courserole);
}


// course invitation: call the functions with specific user roles
//
course_invitation_add_policy_teacher ();
course_invitation_add_policy_ta ();
course_invitation_add_policy_grader ();
course_invitation_add_policy_designer ();







// popup with policy message box shown in course Homepage
//

h_page (/\/courses\/\d+$/, policy_popup_teacher);
h_page (/\/courses\/\d+$/, policy_popup_ta);
h_page (/\/courses\/\d+$/, policy_popup_grader);
h_page (/\/courses\/\d+$/, policy_popup_designer);

// policy dialog: append the policy message box for the role variable
//
function policy_dialog (var_div, var_role)
{
	const INVITATION_DIV = var_div;
	h_element_rendered_nolog(INVITATION_DIV,
		function(el)
		{
			const JQ_INVITATION_A_LINK = "a[href*='?invitation=']";
			var invitation_a_link_href;
			invitation_a_link_href = $( JQ_INVITATION_A_LINK )[0].href;
			const COURSE_A_LINK = invitation_a_link_href.split('?invitation=')
			course_a_link_href = COURSE_A_LINK[0];
			var t_popup_div = '<div id="policy_dialog" title="Policies on Use of IT Services and Resources" style="width: 500px;">' + message_policy(var_role)  + '<br><div class="Button Button--small Button--success" style="padding: 10px;"><a data-method="POST" data-url="' + course_a_link_href + '/enrollment_invitation?accept=true" href="#" style="text-decoration: none;"><span style="color: #FFFFFF; font-size: 1rem;">Agree and accept the course invitation</span></a></div>' + '<br><br></div>';
			$('<script>$( function() { $( "#policy_dialog" ).dialog({height: "auto",width: 500}); } );</' + 'script>').appendTo (document.body);
			$( t_popup_div ).appendTo (document.body);
		}
	);
}

// policy popup for Teacher
//
function policy_popup_teacher ()
{
	courserole = 'Teacher';
	policy_dialog (".ic-notification--success:contains(': " + courserole + "')", courserole);
}

// policy popup for TA
//
function policy_popup_ta ()
{
	courserole = 'TA';
	policy_dialog (".ic-notification--success:contains(': " + courserole + "')", courserole);
}

// policy popup for Grader
//
function policy_popup_grader ()
{
	courserole = 'Grader';
	policy_dialog (".ic-notification--success:contains(': " + courserole + "')", courserole);
}

// policy popup for Designer
//
function policy_popup_designer ()
{
	courserole = 'Designer';
	policy_dialog (".ic-notification--success:contains(': " + courserole + "')", courserole);
}


 (end) policy message on course invitation for Teacher / TA / Grader / Designer roles
 */




/*
 policy message on course invitation (especially for student enrollments) for non-English interface


msg_en = "with the following user role:";
st_en_other = ": Student"; // Deutsch | Italiano - Studente | Norsk (Bokmål) | Norsk (Nynorsk) | Svenska
st_ca = ": Estudiant"; // Català
st_cy = ": Myfyriwr"; // Cymraeg
st_da = ": Studerende"; // Dansk
st_x_k12 = ": Elev"; // Dansk GR/GY | Norsk (Bokmål) GS/VGS | Svenska GR/GY
st_es = ": Estudiante"; // Español
st_fr = ": Étudiant"; // Français | Français (Canada)
st_is = ": Nemandi"; // Íslenska
st_ht = ": Elèv"; // Kreyòl Ayisyen
st_hu = ": Hallgató"; // Magyar
st_nl = ": Cursist"; // Nederlands
st_pl = ": Uczestnik"; // Polski
st_pt = ": Aluno"; // Português | Português do Brasil
st_ru = ": Студент"; // pу́сский | український
st_mi = ": Ākonga"; // Reo Māori (Aotearoa)
st_sl = ": Študent"; // Slovenščina
st_fi = ": Opiskelija"; // Suomi
st_tr = ": Öğrenci"; // Türkçe
st_el = ": Μαθητής"; // Ελληνικά
st_hy = ": Ունկնդիր"; // Հայերեն
//st_he = ""; // עברית
//st_ar = ""; // العربية
//st_fa = ""; // فارسی
st_ko = ": 학생"; // 한국말 (not work because of msg_en = "with the following user role:" included)
st_ja = "。受講生"; // 日本語
st_zhHans = "：学生"; // 简体中文
st_zhHant = "：學生"; // 繁體中文

// advanced course user roles - 한국말
tr_ko = ": 교사";
ta_ko = ": 조교";
ds_ko = ": 과목 디자이너";


const INVITATION_OTHERLANG_DIV = ".ic-notification--success:not(:contains('" + msg_en + "')):not(:contains('" + st_en_other + "')):not(:contains('" + st_ca + "')):not(:contains('" + st_cy + "')):not(:contains('" + st_da + "')):not(:contains('" + st_x_k12 + "')):not(:contains('" + st_es + "')):not(:contains('" + st_fr + "')):not(:contains('" + st_is + "')):not(:contains('" + st_ht + "')):not(:contains('" + st_hu + "')):not(:contains('" + st_nl + "')):not(:contains('" + st_pl + "')):not(:contains('" + st_pt + "')):not(:contains('" + st_ru + "')):not(:contains('" + st_mi + "')):not(:contains('" + st_sl + "')):not(:contains('" + st_fi + "')):not(:contains('" + st_tr + "')):not(:contains('" + st_el + "')):not(:contains('" + st_hy + "')):not(:contains('" + st_ja + "')):not(:contains('" + st_zhHans + "')):not(:contains('" + st_zhHant + "'))";


// course invitation
//
h_element_rendered_nolog(INVITATION_OTHERLANG_DIV,
	function(el)
	{
		$(INVITATION_OTHERLANG_DIV + " .ic-notification__content").append( message_policy('') );
	}
);
h_element_rendered_nolog(".ic-notification--success:contains('" + tr_ko + "')", function(el) { $(".ic-notification--success:contains('" + tr_ko + "')" + " .ic-notification__content").append( message_policy('') ); } );
h_element_rendered_nolog(".ic-notification--success:contains('" + ta_ko + "')", function(el) { $(".ic-notification--success:contains('" + ta_ko + "')" + " .ic-notification__content").append( message_policy('') ); } );
h_element_rendered_nolog(".ic-notification--success:contains('" + ds_ko + "')", function(el) { $(".ic-notification--success:contains('" + ds_ko + "')" + " .ic-notification__content").append( message_policy('') ); } );




// popup with policy message box shown in course Homepage
//

h_page (/\/courses\/\d+$/, policy_popup_otherlang);
h_page (/\/courses\/\d+$/, policy_popup_otherlang_tr_ko);
h_page (/\/courses\/\d+$/, policy_popup_otherlang_ta_ko);
h_page (/\/courses\/\d+$/, policy_popup_otherlang_ds_ko);

// policy popup for other language
//
function policy_popup_otherlang ()
{
	courserole = '';
	policy_dialog (INVITATION_OTHERLANG_DIV, courserole);
}

// policy popup for Teacher (Korean)
//
function policy_popup_otherlang_tr_ko ()
{
	courserole = '';
	policy_dialog (".ic-notification--success:contains('" + tr_ko + "')", courserole);
}

// policy popup for TA (Korean)
//
function policy_popup_otherlang_ta_ko ()
{
	courserole = '';
	policy_dialog (".ic-notification--success:contains('" + ta_ko + "')", courserole);
}

// policy popup for Designer (Korean)
//
function policy_popup_otherlang_ds_ko ()
{
	courserole = '';
	policy_dialog (".ic-notification--success:contains('" + ds_ko + "')", courserole);
}


 (end) policy message on course invitation (especially for student enrollments) for non-English interface
 */










/*
Blackboard Ally
===================== not used =====================
window.ALLY_CFG = {
    'baseUrl': 'https://prod-ap-southeast-1.ally.ac',
    'clientId': 2
};
$.getScript(ALLY_CFG.baseUrl + '/integration/canvas/ally.js');
*/