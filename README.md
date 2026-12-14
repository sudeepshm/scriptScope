Problem 1: Store files in S3 and their details in DynamoDB

Aim: Upload two files to an AWS S3 bucket and store their details in a DynamoDB table.

Step 1: Open AWS Console

La Consola de Administración de AWS

Open Google Chrome.

Visit AWS Management Console.

Log in to your AWS account.

Select a region, for example, Asia Pacific (Mumbai) ap-south-1.

Step 2: Create an S3 bucket

AWS S3 Sync: The Complete Guide to File Synchronization | DataCamp

Search for S3 in the AWS search bar.

Open Amazon S3.

Click Create bucket.

Enter the bucket name:

certs-yourusn 

For example, if your USN is 1BG24CS005, use:

certs-1bg24cs005 

Select the region.

Keep the other settings as default.

Click Create bucket.

Expected result

Your S3 bucket should now be created.

Step 3: Upload two files

AWS S3 Console Hands-On | A Step-by-Step Guide

Open the bucket you created.

Click Upload.

Click Add files.

Select any two files from your computer.

Click Upload.

For example:

certificate1.pdf certificate2.pdf 

Confirm that both files appear inside your bucket.

Step 4: Create a DynamoDB table

DynamoDB Deep Dive for System Design Interviews | Hello Interview System Design in a Hurry

Search for DynamoDB in AWS.

Open Amazon DynamoDB.

Select Tables.

Click Create table.

Enter the table name:

Certificates 

Set the partition key:

USN 

Type: String.

Add a sort key:

CertId 

Type: String.

Keep other settings as default.

Click Create table.

Step 5: Add two items to DynamoDB

Open the Certificates table.

Select Explore table items.

Click Create item.

Add the following attributes.

First item:

USN = 1BG24CS005 CertId = C001 Title = Cloud Computing Certificate FileName = certificate1.pdf 

Click Create item.

Create the second item:

USN = 1BG24CS005 CertId = C002 Title = AWS Certificate FileName = certificate2.pdf 

Click Create item.

Step 6: Query the table

Open Explore table items.

Select the Certificates table.

Choose the Query option.

Enter your USN as the partition key value.

Click Run.

Expected output

You should see two records:

USN CertId Title 1BG24CS005 C001 Cloud Computing Certificate 1BG24CS005 C002 AWS Certificate 

Step 7: Generate a pre-signed URL

A pre-signed URL allows someone to open a private S3 file temporarily without making the entire bucket public.

For this step, use AWS CloudShell.

Open AWS CloudShell from the AWS Console.

Enter the following command, replacing the bucket name and file name.

aws s3 presign s3://certs-1bg24cs005/certificate1.pdf --expires-in 3600 

Press Enter.

Copy the generated URL.

Paste it into your browser.

The certificate should open or download.

Q2. EC2 Linux instance and SSH (Exp 5)

Idea: You rent a Linux virtual machine on AWS, then log in to it from your computer with a key file and run Linux commands.

Launch the instance

Sign in to the AWS console. Set region to Mumbai (ap-south-1).

Search EC2 and click it. Click Launch instance.

Name: MY_EC2.

AMI: choose Ubuntu Server 24.04 LTS (look for the Free tier eligible label).

Instance type: t2.micro or t3.micro (whichever says free tier).

Key pair: click Create new key pair. Name MY_EC, type RSA, format .pem. A file MY_EC.pem downloads. Keep it safe. You cannot download it again.

Network settings: tick Allow SSH traffic from and choose My IP. (Do not leave it open to 0.0.0.0/0.) Tick Allow HTTP if you want a web page later.

Storage: keep the default 8 GiB gp3. Click Launch instance. Click View all instances.

Wait until Instance state = Running and Status check = 2/2 passed. Select it and copy the Public IPv4 address. Take a screenshot.

Connect (use any one method)

Method 1. Browser (fastest, no tools):

Select the instance, click Connect, choose EC2 Instance Connect, click Connect. A black terminal opens in the browser.

Method 2. SSH from your computer.

Open CMD or PowerShell in the folder that has MY_EC.pem:

ssh -i "MY_EC.pem" ubuntu@<Public-IPv4-address> 

Type yes when asked. The username is ubuntu for Ubuntu and ec2-user for Amazon Linux. On Linux or Mac, first run chmod 400 MY_EC.pem, or SSH refuses the key.

Method 3. MobaXterm (your manual):

Click Session, then SSH. Remote host: the public IP. Tick Specify username and type ubuntu. Open Advanced SSH settings, tick Use private key, choose MY_EC.pem, click OK.

If the connection times out:

Open the instance, Security tab, click the security group, Edit inbound rules. Make sure there is one rule: Type SSH, Port 22, Source My IP. Save rules. (Your public IP changes when you change Wi-Fi, so click My IP again.)

Manage the Linux machine (run after login, take screenshots)

whoami # shows: ubuntu uname -a # Linux kernel details lsb_release -a # Ubuntu version df -h # disk space free -h # memory sudo apt update # refresh package list sudo apt install apache2 -y # install a web server sudo systemctl status apache2 mkdir demo && cd demo && echo "Hello from EC2" > hello.txt && cat hello.txt 

Open http:// in a browser to see the Apache page. This needs the HTTP rule (port 80, source 0.0.0.0/0) in the security group.

Manage from the console

Stop (pause, keeps the disk), Start, Reboot: Instance state menu.

Terminate deletes it. Do this at the end so you are not charged.

Result line: A Linux EC2 instance was launched, accessed over SSH using the key pair, and managed with Linux commands.

Q3. DynamoDB (Exp 6)

Idea: DynamoDB is a NoSQL table database. Each item needs a unique partition key (here USN). Other attributes can be different for each item.

A. Console method

Search DynamoDB and open it. Click Create table.

Table name: StudentData1. Partition key: USN, type String. Keep default settings. Click Create table. Wait for status Active.

Open the table, click Explore table items (or Actions), then Create item.

Stay in Form view. Enter the USN value, for example 1BG23CS001.

Click Add new attribute and add Name (String), Department (String), Phone (Number). Click Create item.

Repeat to add 5 or 6 items with different USNs and departments (use CSE for at least two).

Open PartiQL editor and run:

SELECT * FROM StudentData1; SELECT * FROM StudentData1 WHERE Department = 'CSE'; INSERT INTO StudentData1 VALUE {'USN':'1BG23CS007','Name':'Asha','Department':'ISE','Phone':9123456789}; DELETE FROM StudentData1 WHERE USN = '1BG23CS007'; 

Delete the table at the end: select table, Delete, type confirm.

B. JSON method (create a second table, for example StudentJSON)

Create the table with partition key USN (String).

Create item, switch from Form to JSON view, tick DynamoDB JSON if shown, and paste:

{ "USN": {"S": "1BG23CS001"}, "Name": {"S": "Ravi"}, "Department": {"S": "CSE"}, "Phone": {"N": "9876543210"} } 

Click Create item. Add 2 or 3 more the same way. Retrieve them with Explore items or a PartiQL SELECT. Delete the table at the end.

C. AWS CLI method

Easiest way: click the CloudShell icon (terminal icon at the top of the AWS console). The CLI is already installed and logged in. CMD on Windows breaks the quotes in JSON, so avoid it.

Create table

aws dynamodb create-table --table-name StudentCLI \ --attribute-definitions AttributeName=USN,AttributeType=S \ --key-schema AttributeName=USN,KeyType=HASH \ --billing-mode PAY_PER_REQUEST --region ap-south-1 aws dynamodb list-tables --region ap-south-1 

Insert records

aws dynamodb put-item --table-name StudentCLI --region ap-south-1 \ --item '{"USN":{"S":"1BG23CS001"},"Name":{"S":"Ravi"},"Department":{"S":"CSE"},"Phone":{"N":"9876543210"}}' aws dynamodb put-item --table-name StudentCLI --region ap-south-1 \ --item '{"USN":{"S":"1BG23CS002"},"Name":{"S":"Meena"},"Department":{"S":"ISE"},"Phone":{"N":"9123456780"}}' 

Retrieve one item, then all items

aws dynamodb get-item --table-name StudentCLI --region ap-south-1 \ --key '{"USN":{"S":"1BG23CS001"}}' aws dynamodb scan --table-name StudentCLI --region ap-south-1 

Delete one item, then the table

aws dynamodb delete-item --table-name StudentCLI --region ap-south-1 \ --key '{"USN":{"S":"1BG23CS002"}}' aws dynamodb delete-table --table-name StudentCLI --region ap-south-1 

In the output, S means String and N means Number.

Result line: A DynamoDB table was created, items were inserted and retrieved using the console, JSON and CLI, and the table was deleted.

Q5. Git version control: Clone, Commit, Push, Fetch, Pull, Checkout, Reset, Delete

No Git manual was attached, so this uses the standard commands with GitHub. Run everything in Git Bash (installed with Git for Windows).

Idea: Git saves versions of your files on your computer (local repo). GitHub keeps a copy online (remote). Commands move changes between the two.

Setup (once)

On github.com, click New repository. Name: lab-git-demo. Tick Add a README file. Click Create repository.

Click the green Code button and copy the HTTPS URL.

Tell Git who you are:

git config --global user.name "Your Name" git config --global user.email "you@example.com" 

Commands in the order to run them

# 1. CLONE: copy the online repo to your computer

git clone https://github.com/<username>/lab-git-demo.git cd lab-git-demo 

# 2. COMMIT: save a version locally

echo "Hello Git" > file1.txt git status # file1.txt is untracked (red) git add file1.txt # stage it git commit -m "Add file1" git log --oneline # see the commit 

# 3. PUSH: send commits to GitHub

git push origin main 

# 4. FETCH vs PULL: first change the repo online

On GitHub, open README.md, click the pencil icon, add a line, click Commit changes.

git fetch origin # downloads the change but does NOT merge it git status # says: your branch is behind 'origin/main' git pull origin main # fetch + merge: your files now update 

# 5. CHECKOUT: branches and switching

git branch # list branches git checkout -b feature1 # create and switch to a new branch echo "new feature" > file2.txt git add . && git commit -m "Add file2" git checkout main # switch back: file2.txt is gone here git checkout feature1 # switch again: file2.txt is back git push origin feature1 # push the branch 

# 6. RESET: undo

echo "mistake" >> file1.txt git add file1.txt git reset HEAD file1.txt # unstage (file change stays) git commit -am "Bad commit" git reset --soft HEAD~1 # undo the commit, keep changes staged git reset --hard HEAD~1 # undo the commit AND throw the changes away 

# 7. DELETE

git checkout main git rm file1.txt # delete a file git commit -m "Remove file1" git push origin main git branch -d feature1 # delete local branch (use -D to force) git push origin --delete feature1 # delete remote branch 

Delete the whole repository:

On GitHub open the repo, Settings, scroll to Danger Zone, Delete this repository, and type the name. To remove your local copy, delete the lab-git-demo folder.

Common problems

Push asks for a password: GitHub no longer accepts your account password in Git. When it asks, use a Personal Access Token: GitHub, Settings, Developer settings, Personal access tokens, Tokens (classic), Generate new token, tick repo, copy it, and paste it as the password. Or run gh auth login if GitHub CLI is installed.

Branch is called master instead of main: use the name that git branch shows.

git pull shows a merge editor: type :wq and press Enter to accept it.

Result line: A repository was cloned, changes were committed and pushed, remote changes were fetched and pulled, branches were switched, commits were reset, and files and branches were deleted.

Q6. CI/CD pipeline (Exp 8)

Idea: You keep a website file in a code repository (CodeCommit). A pipeline (CodePipeline) copies it to an S3 bucket that hosts the website. When you edit the file, the pipeline runs again by itself and the website updates.

Use your lowercase USN in names, for example cicd-1bg23cs001.

Step 1. Website bucket

S3, Create bucket. Name: cicd-. Untick Block all public access and tick the acknowledgement. Click Create bucket.

Open the bucket, Properties tab, scroll to Static website hosting, Edit, Enable. Index document: index.html. Save changes.

Permissions tab, Bucket policy, Edit. Paste this and Save changes. Replace with your value:

{ "Version": "2012-10-17", "Statement": [{ "Effect": "Allow", "Principal": "*", "Action": "s3:GetObject", "Resource": "arn:aws:s3:::cicd-<usn>/*" }] } 

Note that the manual's 2026-12-01 is wrong. It must be 2012-10-17.

Step 2. CodeCommit repository

Open CodeCommit, Create repository. Name: dept-site. Click Create.

Click Add file, then Create file. File name: index.html. Paste, and commit to branch main (give any author name and email):

<!DOCTYPE html> <html> <head><title>Department of Computer Science and Engineering</title></head> <body> <h1>BNM Institute of Technology</h1> <h2>Department of Computer Science and Engineering</h2> <p>Version 1</p> </body> </html> 

Step 3. Pipeline

Open CodePipeline, Create pipeline, choose Build custom pipeline, Next.

Name: site-pipeline. Type: V2. Service role: New service role. (Learner Lab: Existing service role, LabRole.) Next.

Source: provider AWS CodeCommit, repository dept-site, branch main. Next.

Build stage: click Skip build stage and confirm.

Test stage: Skip test stage.

Deploy: provider Amazon S3, bucket cicd-, tick Extract file before deploy. Next, then Create pipeline.

Wait until Source and Deploy both show Succeeded. Take a screenshot.

Open S3, cicd-, Properties, scroll to the end, and open the Bucket website endpoint link. The page shows Version 1. Take a screenshot.

Step 4. Automatic update

In CodeCommit, dept-site, open index.html, click Edit, change Version 1 to Version 2, and Commit changes.

Go to CodePipeline. A new execution starts by itself.

When it shows Succeeded, refresh the website tab. It now shows Version 2. Take screenshots of both versions.

If something fails

Website shows 403 Forbidden: Block public access is still on, or the bucket policy was not saved. Check Step 1 point 1 and 3.

Policy gives an error: check Version is 2012-10-17 and that the bucket name in Resource is exact.

Deploy stage fails: make sure Extract file before deploy was ticked, and the role is LabRole in Learner Lab.

CodeCommit is not available for your account: ask your lab staff. A GitHub repository can be used as the Source instead.

Result line: Every commit to the repository automatically triggered the pipeline and redeployed the website to S3, which shows CI/CD automation.

