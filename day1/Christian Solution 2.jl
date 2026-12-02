function main() 

    filepath = joinpath(@__DIR__, "numbers.txt")
    numbers = parse.(BigInt, eachline(filepath))

    frequencyTable = Dict{BigInt, Int}()
    #can't use frequenceTable[x] = frequencyTable[x] + 1 because it will throw an error if x isn't a key
    foreach(x -> frequencyTable[x] = get!(frequencyTable, x, 0) + 1, numbers)
    num_1 = numbers[1]
    num_2 = numbers[1]
    num_3 = numbers[1]


    #MOST COMMON (PART 1)
    for i in 1:length(numbers)
        val = numbers[i]
        fq = frequencyTable[val]
        if val == num_1 || val == num_2 || val == num_3
            continue
        end
        if fq > frequencyTable[num_3] 
            num_3 = val
            if fq > frequencyTable[num_2]   
                num_3, num_2 = num_2,  val
                if fq > frequencyTable[num_1]
                    num_2, num_1 = num_1, val
                end
            end
        end
    end
    
    #println("The most common number is: ", num_1, " with frequency: ", frequencyTable[num_1])
    #println("The second most common number is: ", num_2, " with frequency: ", frequencyTable[num_2])
    #println("The third most common number is: ", num_3, " with frequency: ", frequencyTable[num_3])
    #println("The product of the three most common numbers is: ", num_1 * num_2 * num_3)
    println(num_1 * num_2 * num_3)

    #LEAST COMMON (PART 2)

    for i in 1:length(numbers)
        val = numbers[i]
        fq = frequencyTable[val]
        if val == num_1 || val == num_2 || val == num_3
            continue
        end
        if fq < frequencyTable[num_3] 
            num_3 = val
            if fq < frequencyTable[num_2]   
                num_3, num_2 = num_2,  val
                if fq < frequencyTable[num_1]
                    num_2, num_1 = num_1, val
                end
            end
        end
    end

    #println("The least common number is: ", num_1, " with frequency: ", frequencyTable[num_1])
    #println("The second least common number is: ", num_2, " with frequency: ", frequencyTable[num_2])
    #println("The third least common number is: ", num_3, " with frequency: ", frequencyTable[num_3])
    #println("The product of the three least common numbers is: ", num_1 * num_2 * num_3)
    println(num_1 * num_2 * num_3)
end

main()